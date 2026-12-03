#!/usr/bin/env python3
"""Self-check for build.py: python3 scripts/test_build.py"""
import build

FLOW = '''<section class="flow-player" data-steps="3"><nav class="flow-stages"><button type="button" data-go="1">a</button><button data-go="2">b</button></nav>
<svg viewBox="0 0 1 1"><g data-show="1-2"><rect/></g><g data-show="2 3" class="x"><rect/></g><line data-show="3" x1="0"/><circle data-show="2" r="1" /></svg>
<div class="flow-step" data-show="1">one</div><div class="flow-step" data-show="2">two</div><div class="flow-step" data-show="3" hidden>three</div>
<strong data-show="1">v1</strong><strong data-show="2-3">v2</strong>
<label class="flow-seek"><input type="range"><output></output></label></section>'''

out = build.first_step(FLOW)
assert '<g data-show="1-2">' in out, 'a step-1 layer must stay untouched'
assert '<g data-show="2 3" class="is-off x">' in out, 'a later SVG layer gets is-off'
assert '<line data-show="3" x1="0" class="is-off"/>' in out and '<circle data-show="2" r="1" class="is-off"/>' in out, 'self-closing SVG tags'
assert '<div class="flow-step" data-show="1">one' in out and '<div class="flow-step" data-show="2" hidden>two' in out, 'only the step-1 card shows'
assert 'hidden hidden' not in out, 'an already hidden card is not marked twice'
assert '<strong data-show="1">v1' in out and '<strong data-show="2-3" hidden>v2' in out, 'one status value shows'
assert out.count('aria-current="step"') == 1 and 'data-go="1" aria-current="step"' in out, 'stage 1 is highlighted'
assert '<output>1 / 3</output>' in out, 'the counter is filled in'
assert build.first_step(out) == out, 'running it twice changes nothing'
print('ok')
