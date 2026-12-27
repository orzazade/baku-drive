"""Copies out of Epic's Game Animation Sample what its walking player needs, and nothing else: walking_parts.py <the sample's Content> <our Content>
A file of Unreal names all files it uses. From the player on, those names are followed. Two stay without what they name: AC_VisualOverrideManager and ABP_GenericRetarget lead to
Epic's other figures (6 GB); the first goes out of the player anyway, the second gets our man instead (tools/unreal_walking.py)."""
import os, re, subprocess, sys
src, out = sys.argv[1:3]; names = re.compile(rb'/Game/[^\x00-\x1f"\'.:]+'); ENDS = ('.uasset', '.umap', '.ubulk', '.uexp')
FIRST = ('/Game/Blueprints/SandboxCharacter_CMC', '/Game/Blueprints/RetargetedCharacters/ABP_GenericRetarget', '/Game/Characters/UEFN_Mannequin/Rigs/IK_UEFN_Mannequin'); LAST = ('AC_VisualOverrideManager', 'ABP_GenericRetarget')
def files(name): return [name[5:] + e for e in ENDS if os.path.exists(src + name[5:] + e)]
todo = list(FIRST); seen = set(todo); bad = [n for n in FIRST if not files(n)]
if bad: sys.exit(f'not in the sample: {bad}')
while todo:
    n = todo.pop()
    if n.split('/')[-1] in LAST: continue
    for r in {x.decode('latin1') for x in names.findall(open(src + files(n)[0], 'rb').read())} - seen:
        if files(r): seen.add(r); todo.append(r)
size = 0
for f in sorted(f for n in seen for f in files(n)):
    os.makedirs(os.path.dirname(out + f), exist_ok=True); size += os.path.getsize(src + f); subprocess.check_call(['cp', '-c', src + f, out + f])
# The names its moves and sounds call each other by.
subprocess.check_call(['cp', src + '/../Config/DefaultGameplayTags.ini', out + '/../Config/DefaultGameplayTags.ini'])
print(f'{len(seen)} parts of the Game Animation Sample, {size / 1e6:.0f} MB')
