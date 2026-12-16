#!/usr/bin/env bash
# Phần D: bash partd.sh d1 | d2 | d3 | all
cd "$(dirname "$0")" || exit 1
mkdir -p evidence
P=da3-4289
H2=10.142.189.74
SRV3=10.142.189.138

log()   { echo; echo "[$(date +%T)] $*"; }
now()   { date +%s%3N; }
secs()  { local ms=$(( $(now) - $1 )); printf '%d.%d' $((ms/1000)) $((ms%1000/100)); }
stamp() { while IFS= read -r line; do echo "$(date +%T) ${line%$'\r'}"; done; }
nbr()   { docker exec $P-$1-1 vtysh -c "show ip ospf neighbor"; }
trace() { docker exec $P-h1-1 traceroute -n "$1"; }
py()    { docker exec $P-netauto-1 python -u "$@"; }

# Chỉ gây sự cố khi mạng đang PASS
check() {
  local out
  log "Kiểm tra mạng trước khi gây sự cố"
  if [ -n "$(docker ps -q --filter "name=$P-" --filter status=paused)" ]; then
    echo "Có container đang bị pause, dừng lại."; return 1
  fi
  if ! out=$(py verify.py 2>&1); then
    echo "$out" | tail -25
    echo "Mạng chưa PASS, dừng lại. Chạy: bash partd.sh d2"; return 1
  fi
  echo "RESULT: PASS"
}

start_ping() {
  # Ctrl+C hay kết thúc đều tắt ping và unpause R2
  trap 'exit 130' INT TERM
  trap '{ docker exec $P-h1-1 pkill -INT ping; docker unpause $P-r2-1; } >/dev/null 2>&1' EXIT
  docker exec $P-h1-1 pkill -INT ping 2>/dev/null
  docker exec -t $P-h1-1 ping "$1" 2>&1 | stamp > "$2" &
}
stop_ping() { docker exec $P-h1-1 pkill -INT ping; wait; }

# Chờ neighbor $2 biến mất trên router $1, tối đa 120 giây
wait_gone() {
  while nbr "$1" | grep "^$2 " > /dev/null; do
    [ $(( $(now) - t0 )) -gt 120000 ] && { log "Quá 120 s, $1 vẫn còn $2"; return; }
    sleep 0.2
  done
  log "$1 mất neighbor $2 sau $(secs $t0) s"
}

# Số seq bị thiếu, tính cả trường hợp mất tới cuối
lost() {
  grep "packets transmitted" "$1"
  awk 'BEGIN { p = -1 }
       /seq=/ { split($0, a, "seq="); s = a[2] + 0
         if (n++ && s > p + 1) { g = 1
           printf "Mất seq %d-%d (%d gói): trả lời cuối %s, thông lại %s\n", p+1, s-1, s-p-1, t, $1 }
         p = s; t = $1 }
       /packets transmitted/ { tx = $2 }
       END {
         if (tx > p + 1) { g = 1
           printf "Mất %d gói cuối: trả lời cuối %s, không thông lại\n", tx-p-1, t }
         if (!g) print "Không mất gói nào" }' "$1"
}

d1() {
  check || return 1
  log "Trước sự cố"; nbr r1; trace $SRV3
  start_ping $SRV3 evidence/D1-ping.txt; sleep 10
  log "docker network disconnect ${P}_l13 $P-r1-1"; t0=$(now)
  docker network disconnect ${P}_l13 $P-r1-1
  wait_gone r1 10.142.89.3; nbr r1
  echo "Chờ R3 hết dead interval, tối đa khoảng 40 giây..."
  wait_gone r3 10.142.89.1; nbr r3
  sleep 5; stop_ping
  log "Gói ping bị mất"; lost evidence/D1-ping.txt
  log "Sau sự cố"; trace $SRV3; docker exec $P-r1-1 ip route
  log "verify.py (sẽ FAIL, mất khoảng 2 phút)"; py verify.py; log "Mã thoát: $?"
}

d2() {
  # Lấy lại đúng mật khẩu đang dùng, không in ra màn hình
  export NET_PASS="$(docker exec $P-netauto-1 printenv NET_PASS)"
  log "docker compose up -d --force-recreate --no-deps r1"; t0=$(now)
  docker compose up -d --force-recreate --no-deps r1
  for i in $(seq 30); do
    docker exec $P-netauto-1 python -c \
      "import socket; socket.create_connection(('172.20.89.11', 22), 2)" 2>/dev/null && break
    sleep 1
  done
  sleep 2
  log "running-config của R1 trước khi deploy"
  docker exec $P-r1-1 vtysh -c "show running-config"
  log "Bắt đầu backup -> deploy -> verify --save"; t1=$(now)
  { py backup.py && py deploy.py && py verify.py --save; echo "Mã thoát: $?"; } 2>&1 | stamp
  log "Xong, đã lưu: $(secs $t1) s từ backup.py, $(secs $t0) s từ lúc tạo lại R1"
  docker exec $P-r1-1 ip route
}

d3() {
  check || return 1
  log "Trước sự cố"; nbr r1; trace $H2
  start_ping $H2 evidence/D3-ping.txt; sleep 10
  log "docker pause $P-r2-1"; t0=$(now)
  docker pause $P-r2-1
  echo "Chờ R1 và R3 hết dead interval, tối đa khoảng 40 giây..."
  sleep 15; log "15 s sau khi pause (xem Dead Time)"; nbr r1
  wait_gone r1 10.142.89.2; nbr r1; docker exec $P-r1-1 ip route
  wait_gone r3 10.142.89.2; docker exec $P-r1-1 ip route
  sleep 20
  log "docker unpause $P-r2-1"
  docker unpause $P-r2-1
  echo "Chờ 60 giây cho OSPF hội tụ lại..."
  sleep 60; stop_ping
  log "Gói ping bị mất"; lost evidence/D3-ping.txt
  log "verify.py"; py verify.py; log "Mã thoát: $?"
}

run() { "$1" 2>&1 | tee "evidence/${1^^}.txt"; return "${PIPESTATUS[0]}"; }

case "$1" in
  d1|d2|d3) run "$1" ;;
  all) run d1 && run d2 && run d3 ;;
  *) echo "Cách dùng: bash partd.sh d1|d2|d3|all" ;;
esac
