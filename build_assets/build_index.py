#!/usr/bin/env python3
"""Assemble the self-contained index.html from template + extracted assets."""
import base64, html, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent          # build_assets/
repo = root.parent

tpl_path = root / 'template.html'
if not tpl_path.exists():
    sys.exit('template.html missing')

tpl = tpl_path.read_text(encoding='utf-8')

def b64_data_uri(name: str) -> str:
    p = root / name
    return 'data:image/png;base64,' + base64.b64encode(p.read_bytes()).decode()


def ascii_table() -> str:
    """Lafore Appendix A-style ASCII chart as an interactive HTML table (0-127)."""
    names = {0: 'NUL', 1: 'SOH', 2: 'STX', 3: 'ETX', 4: 'EOT', 5: 'ENQ', 6: 'ACK',
             7: 'BEL', 8: 'BS', 9: 'TAB', 10: 'LF', 11: 'VT', 12: 'FF', 13: 'CR',
             14: 'SO', 15: 'SI', 16: 'DLE', 17: 'DC1', 18: 'DC2', 19: 'DC3',
             20: 'DC4', 21: 'NAK', 22: 'SYN', 23: 'ETB', 24: 'CAN', 25: 'EM',
             26: 'SUB', 27: 'ESC', 28: 'FS', 29: 'GS', 30: 'RS', 31: 'US',
             32: 'SP', 127: 'DEL'}
    def esc(s: str) -> str:
        return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    out = ['<table class="ascii" id="asc-grid"><thead><tr><th>hex</th>']
    for h in range(16):
        out.append(f'<th>{h:X}</th>')
    out.append('</tr></thead><tbody>')
    for base in range(0, 128, 16):
        out.append(f'<tr><th>{base >> 4:X}x</th>')
        for c in range(base, base + 16):
            nm = names.get(c, chr(c) if 32 <= c < 127 else '?')
            if c == 32:
                glyph = '&nbsp;'
            elif 33 <= c < 127:
                glyph = esc(chr(c))
            elif c == 127:
                glyph = '␡'
            else:
                glyph = f'<span style="opacity:.55">{nm}</span>'
            out.append(f'<td class="asc-cell" id="asc-c{c}" data-c="{c}" '
                       f'title="{c} 0x{c:02X} {nm}">{glyph}</td>')
        out.append('</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


repl = {
    '{{IMG_FIG1_1}}':    b64_data_uri('fig1_1.png'),
    '{{IMG_FIG1_2}}':    b64_data_uri('fig1_2.png'),
    '{{IMG_FIG1_3}}':    b64_data_uri('fig1_3.png'),
    '{{IMG_FIG1_4}}':    b64_data_uri('fig1_4.png'),
    '{{IMG_CARTOON1}}':  b64_data_uri('rast_p34_5532.png'),
    '{{IMG_CARTOON2}}':  b64_data_uri('rast_p38_3521.png'),
    '{{IMG_C2FIG2_1}}':  b64_data_uri('c2fig2_1.png'),
    '{{IMG_C2FIG2_5}}':  b64_data_uri('c2fig2_5.png'),
    '{{IMG_C2FIG2_6}}':  b64_data_uri('c2fig2_6.png'),
    '{{IMG_C3FIG3_1}}':  b64_data_uri('c3fig3_1b.png'),
    '{{IMG_C3FIG3_5}}':  b64_data_uri('c3fig3_5.png'),
    '{{IMG_C3FIG3_9}}':  b64_data_uri('c3fig3_9b.png'),
    '{{IMG_C4FIG4_1}}':  b64_data_uri('c4fig4_1.png'),
    '{{IMG_C4CARTOON1}}': b64_data_uri('c4rast_p148.png'),
    '{{IMG_C4CARTOON2}}': b64_data_uri('c4rast_p150.png'),
    '{{IMG_C5FIG5_1}}':   b64_data_uri('c5fig5_1.png'),
    '{{IMG_C5FIG5_22}}':  b64_data_uri('c5fig5_22.png'),
    '{{IMG_C5FIG5_35}}':  b64_data_uri('c5fig5_35.png'),
    '{{IMG_C5FIG5_42}}':  b64_data_uri('c5fig5_42.png'),
    '{{IMG_C5FIG5_56}}':  b64_data_uri('c5fig5_56.png'),
    '{{IMG_C6FIG6_1}}':   b64_data_uri('c6fig6_1.png'),
    '{{IMG_C6FIG6_2}}':   b64_data_uri('c6fig6_2.png'),
    '{{IMG_C6FIG6_4}}':   b64_data_uri('c6fig6_4.png'),
    '{{IMG_C6FIG6_6}}':   b64_data_uri('c6fig6_6.png'),
    '{{IMG_C8FIG8_1}}':   b64_data_uri('c8fig8_1.png'),
    '{{IMG_C8FIG8_3}}':   b64_data_uri('c8fig8_3.png'),
    '{{IMG_C8FIG8_5}}':   b64_data_uri('c8fig8_5.png'),
    '{{IMG_C8FIG8_8}}':   b64_data_uri('c8fig8_8.png'),
    '{{IMG_C8FIG8_9}}':   b64_data_uri('c8fig8_9.png'),
    '{{IMG_C9FIG9_1}}':   b64_data_uri('c9fig9_1.png'),
    '{{IMG_C9FIG9_5}}':   b64_data_uri('c9fig9_5.png'),
    '{{IMG_C9FIG9_8}}':   b64_data_uri('c9fig9_8.png'),
    '{{IMG_C9FIG9_10}}':  b64_data_uri('c9fig9_10.png'),
    '{{IMG_C9FIG9_13}}':  b64_data_uri('c9fig9_13.png'),
    '{{IMG_C10FIG10_1}}': b64_data_uri('c10fig10_1.png'),
    '{{IMG_C10FIG10_7}}': b64_data_uri('c10fig10_7.png'),
    '{{IMG_C10FIG10_8}}': b64_data_uri('c10fig10_8.png'),
    '{{IMG_C10FIG10_12}}': b64_data_uri('c10fig10_12.png'),
    '{{IMG_C10FIG10_14}}': b64_data_uri('c10fig10_14.png'),
    '{{IMG_C11FIG11_1}}': b64_data_uri('c11fig11_1.png'),
    '{{IMG_C11FIG11_4}}': b64_data_uri('c11fig11_4.png'),
    '{{IMG_C11FIG11_7}}': b64_data_uri('c11fig11_7.png'),
    '{{IMG_C11FIG11_12}}': b64_data_uri('c11fig11_12.png'),
    '{{IMG_C11FIG11_14}}': b64_data_uri('c11fig11_14.png'),
    '{{IMG_C12FIG12_1}}': b64_data_uri('c12fig12_1.png'),
    '{{IMG_C12FIG12_2}}': b64_data_uri('c12fig12_2.png'),
    '{{IMG_C12FIG12_6}}': b64_data_uri('c12fig12_6.png'),
    '{{IMG_C12FIG12_11}}': b64_data_uri('c12fig12_11.png'),
    '{{IMG_C12FIG12_17}}': b64_data_uri('c12fig12_17.png'),
    '{{IMG_C13FIGA_1}}':  b64_data_uri('c13figA_1.png'),
    '{{IMG_C13FIGA_2}}':  b64_data_uri('c13figA_2.png'),
}

snips = {
    '{{CODE_PROCEDURAL}}': 's1_procedural.cpp',
    '{{CODE_OOP}}':        's2_oop.cpp',
    '{{CODE_INHERITANCE}}':'s3_inheritance.cpp',
    '{{CODE_POLY}}':       's4_overload.cpp',
    '{{CODE_BOOCH}}':      'booch_shape.cpp',
    '{{CODE_FIRST}}':      's5_first.cpp',
    '{{CODE_VARS}}':       's6_variables.cpp',
    '{{CODE_TYPES}}':      's7_types.cpp',
    '{{CODE_DECISIONS}}':  's8_decisions.cpp',
    '{{CODE_LOOPS}}':      's9_loops.cpp',
    '{{CODE_SWITCH}}':     's10_switch.cpp',
    '{{CODE_STRUCT}}':     's11_struct.cpp',
    '{{CODE_CARD}}':       's12_card.cpp',
    '{{CODE_ENUM}}':       's13_enum.cpp',
    '{{CODE_FUNCS}}':      's14_functions.cpp',
    '{{CODE_REFS}}':       's15_reference.cpp',
    '{{CODE_RECURSION}}':  's16_overload_recursion.cpp',
    '{{CODE_SIMPLE}}':     's17_simple_class.cpp',
    '{{CODE_CTORS}}':      's18_ctors.cpp',
    '{{CODE_CARD2}}':      's19_card_ctor.cpp',
    '{{CODE_ARRAYS}}':     's20_arrays.cpp',
    '{{CODE_AOO}}':        's21_array_objects.cpp',
    '{{CODE_STRINGS}}':    's22_strings.cpp',
    '{{CODE_UNARY}}':      's23_unary.cpp',
    '{{CODE_BINARY}}':     's24_binary.cpp',
    '{{CODE_CONVERT}}':    's25_convert.cpp',
    '{{CODE_DERIVED}}':    's26_derived.cpp',
    '{{CODE_HIER}}':       's27_hierarchy.cpp',
    '{{CODE_AGG}}':        's28_aggregate.cpp',
    '{{CODE_BASICS}}':     's29_basics.cpp',
    '{{CODE_ARRAYS}}':     's30_arrays.cpp',
    '{{CODE_LIST}}':       's31_linkedlist.cpp',
    '{{CODE_VIRTUAL}}':    's32_virtual.cpp',
    '{{CODE_ABSTRACT}}':   's33_abstract.cpp',
    '{{CODE_FRIENDS}}':    's34_friends.cpp',
    '{{CODE_STREAMS}}':    's35_streams.cpp',
    '{{CODE_FILEIO}}':     's36_fileio.cpp',
    '{{CODE_PLAYERIO}}':   's37_playerio.cpp',
    '{{CODE_MULTIFILE}}':  's38_multifile.cpp',
    '{{CODE_NAMESPACE}}':  's39_namespace.cpp',
    '{{CODE_ELEV}}':       's40_elev.cpp',
    '{{CODE_FNTPL}}':      's41_fn_template.cpp',
    '{{CODE_STACK}}':      's42_stack.cpp',
    '{{CODE_EXC}}':        's43_exc.cpp',
    '{{CODE_STLALGO}}':    's44_stl_algo.cpp',
    '{{CODE_STLSEQ}}':     's45_seqcontainers.cpp',
    '{{CODE_STLASSOC}}':   's46_assoc.cpp',
    '{{CODE_LANDLORD}}':   's47_landlord.cpp',
}
for key, fn in snips.items():
    src = (root / 'snippets' / fn).read_text(encoding='utf-8')
    # strip the first "illustrative" banner line if present for the OOP one only
    repl[key] = html.escape(src)

repl['{{ASCII_TABLE}}'] = ascii_table()

out = tpl
for k, v in repl.items():
    if k not in out:
        print(f'WARN: placeholder {k} not found in template')
    out = out.replace(k, v)

left = set(re.findall(r'\{\{[A-Z0-9_]+\}\}', out))
if left:
    print('WARN: unfilled placeholders:', left)

# sanity checks
for probe in ('<!DOCTYPE html>', '</html>', 'data:image/png;base64,', 'Chapter 1'):
    assert probe in out, f'missing {probe!r}'

dest = repo / 'index.html'
dest.write_text(out, encoding='utf-8')
print(f'wrote {dest} ({len(out)/1024:.0f} KB)')

# quick structural validation
from html.parser import HTMLParser
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack=[]; self.errs=[]
    def handle_starttag(self, tag, attrs):
        if tag not in VOID: self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in VOID: return
        if self.stack and self.stack[-1]==tag: self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack[-1]!=tag:
                self.errs.append('unclosed '+self.stack.pop())
            if self.stack: self.stack.pop()
        else:
            self.errs.append('stray </'+tag+'>')
p = P(); p.feed(out)
if p.stack: print('WARN unclosed at EOF:', p.stack[-10:])
if p.errs: print('WARN tag issues:', p.errs[:10], '...' if len(p.errs)>10 else '')
print('validation done')
