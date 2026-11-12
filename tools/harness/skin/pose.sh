#!/bin/bash
# pose.sh: what a pose capture writes (capture_dx12_pose). Runs skin.exe twice
# with pose_at=1, which writes the bones every frame, and with the capture
# asked for by a request file in dx12_poses, as a viewer asks for one: once
# with a mod for the square (mode 0) and a second mesh no mod is for, whose
# dispatches have a view of the first bone only, and once rigid (mode 17), with
# a view of both bones. pose_check.py checks the folder the DLL wrote under
# dx12_poses each time. Exits with 1 when something is off.
cd "$(dirname "$0")" || exit 1
[ -x run/skin.exe ] || { echo "no run folder: run setup.sh first"; exit 1; }
ok=0

# run <mode> <skin.exe arguments> <meshes> <bones of each view>
run() {
	rm -rf run/dx12_poses run/Mods/skin run/d3d11_log.txt run/dx12_report.txt
	python make_mod.py run/Mods/skin $1 || return 1
	mkdir -p run/dx12_poses && : > run/dx12_poses/request
	(cd run && ./skin.exe frames=80 pose_at=1 $2 > pose.log 2>&1) || { echo "skin.exe failed:"; tail -5 run/pose.log; return 1; }
	[ ! -e run/dx12_poses/request ] || { echo "the request file was not taken"; return 1; }
	python pose_check.py run $3 $4 80
}

run 0 second 2 1 || ok=1
run 17 rigid 1 2 || ok=1
grep -a "\*\*\* Frame\|capture_dx12_pose " run/d3d11_log.txt run/dx12_report.txt 2>/dev/null | head -4
[ $ok = 0 ] && echo "pose capture ok" || echo "pose capture FAILED"
exit $ok
