# pose_check.py <run folder> <meshes> <bones of each view> <frames>: for
# pose.sh. Checks the one folder a pose capture wrote under dx12_poses of the
# run folder: that many `mesh` lines in pose.txt, and for each mesh the matrices
# of the bones its view covers, as skin.exe pose_at uploaded them in one of the
# frames it ran for. Exits with 1 when something is off.
import glob
import os
import struct
import sys

run, want_meshes, want_bones, frames = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
folders = sorted(glob.glob(os.path.join(run, 'dx12_poses', 'pose-*')))
if len(folders) != 1:
    sys.exit('expected one capture folder, found %d' % len(folders))
meshes = []
for line in open(os.path.join(folders[0], 'pose.txt')):
    if line.startswith('mesh '):
        meshes.append(dict(kv.split('=', 1) for kv in line.split()[1:]))
ok = len(meshes) == want_meshes
print('%d meshes in pose.txt (%d expected)' % (len(meshes), want_meshes))
for m in meshes:
    good = m.get('bones') == str(want_bones) and m.get('bone_stride') == '64' and m.get('source') == 'upload' and 'file' in m
    stamp = None
    if good:
        data = open(os.path.join(folders[0], m['file']), 'rb').read()
        good = len(data) == 64 * want_bones == int(m.get('bytes', 0))
        floats = struct.unpack('<%df' % (len(data) // 4), data)
        # Float 0 is 1 + the frame the bones were written in; 23, of the
        # second bone, is what the shader moves a rigid mesh by
        stamp = floats[0] if floats else None
        rest = [v for i, v in enumerate(floats) if i not in (0, 23)]
        good = (good and 2 <= floats[0] <= frames and floats[0] == int(floats[0]) and not any(rest)
                and (want_bones < 2 or abs(floats[23] - 0.8) < 1e-6))
    print('  weights %s vertices %s modded %s: %s bones from %s, written in frame %s -> %s' % (
        m.get('weights'), m.get('vertices'), m.get('modded'), m.get('bones'), m.get('source'),
        None if stamp is None else int(stamp) - 1, 'ok' if good else 'WRONG'))
    ok = ok and good
if want_meshes == 2 and sorted(m.get('modded') for m in meshes) != ['0', '1']:
    print('  expected one mesh a mod skinned and one it did not')
    ok = False
sys.exit(0 if ok else 1)
