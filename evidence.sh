#!/usr/bin/env bash
# Thu bằng chứng phần A, B, C vào thư mục evidence/
cd "$(dirname "$0")" || exit 1
mkdir -p evidence
dc="docker compose exec -T"
run() { echo "\$ $*"; "$@"; echo "(mã thoát: $?)"; echo; }

{
  run docker compose ps
  run docker network ls --filter name=da3-4289
  run $dc h1 ip route
  run $dc r1 ip route
} 2>&1 | tee evidence/A.txt

{
  run $dc netauto python -u backup.py
  run $dc netauto python -u deploy.py --dry-run
  run $dc netauto python -u deploy.py
  run $dc netauto python -u deploy.py      # lần 2: không được lỗi
  for r in r1 r2 r3; do run $dc $r vtysh -c "show running-config"; done
} 2>&1 | tee evidence/B.txt

{
  run $dc netauto python -u verify.py --save
  run ls -l scripts/backups
  run $dc h1 ping -c 3 10.142.189.74
  run $dc h1 wget -qO- http://10.142.189.138
  run $dc h1 traceroute -n 10.142.189.138
} 2>&1 | tee evidence/C.txt

# Ca cố ý sai: đổi LAN của r3, xong tự trả inventory về như cũ
bak=$(mktemp)
cp scripts/inventory.yaml "$bak"
trap 'cp "$bak" scripts/inventory.yaml' EXIT
sed -i 's#10.142.189.128/26#10.142.189.192/26#' scripts/inventory.yaml
{
  run diff "$bak" scripts/inventory.yaml
  run $dc netauto python -u verify.py
} 2>&1 | tee evidence/C-sai.txt
