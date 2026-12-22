"""Check the optional preset against the Forge key registry, without starting Minecraft."""
from pathlib import Path
from collections import defaultdict
import sys
root = Path(__file__).resolve().parents[2]
source = Path(__file__).with_name("default-keys.txt")
pairs = [line.split(":",1) for line in source.read_text(encoding="utf8").splitlines()]
keys = dict(pairs)
assert len(keys)==len(pairs)==145
changes = {
    "gui.xaero_new_waypoint":"j", "gui.xaero_enlarge_map":"n",
    "key.sethorse.desc":"h:SHIFT", "key.callhorse.desc":"h",
    "key.showstats.desc":"k:ALT", "key.special_ability":"grave.accent",
    "key.inventoryhud.openconfig":"i:ALT", "iris.keybind.reload":"f6",
    "key.rustic_engineer.turn_goggles":"comma", "key.rustic_engineer.turn_glider":"period",
    "key.rustic_engineer.speed_booster_key":"left.alt",
    "key.apotheosis.toggle_radial_mining":"keypad.6",
    "key.faunify.shoulder_mount":"keypad.7",
}
for key,value in changes.items():
    assert 'key_'+key in keys
    keys['key_'+key]='key.keyboard.'+value
groups=defaultdict(list)
for key,value in keys.items():
    if value!='key.keyboard.unknown':groups[value].append(key)
for binding,group in groups.items():
    if len(group)<2:continue
    # JEI click targets and recipe screens, vehicle movement and Jade's sneak hint.
    active=[x for x in group if not x.startswith(('key_key.jei.','key_key.rustic_engineer.','key_key.jade.show_details'))]
    assert len(active)<=1,(binding,group)
    print(binding, group)
data=''.join(f'{k}:{v}\n' for k,v in keys.items()).encode()
target=root/'launcher/controls-preset.txt'
if '--write' in sys.argv:target.write_bytes(data)
if target.read_bytes()!=data:raise ValueError('Unexpected preset')
print(len(keys),'bindings')
