"""Render selectable standalone monospaced PDF excerpts, grouped by source page."""
from html import escape


def code_gallery(doc, first_pdf_page, last_pdf_page):
    html=[]
    count=0
    for idx in range(first_pdf_page-1,last_pdf_page):
        lines=[]
        for block in doc[idx].get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                spans=line['spans']
                mono=[s for s in spans if 'Cousine' in s['font'] or 'Courier' in s['font']]
                chars=sum(len(s['text'].strip()) for s in spans)
                if mono and sum(len(s['text'].strip()) for s in mono)/max(chars,1)>=.65:
                    lines.append(line)
        if not lines:
            continue
        count+=1
        lines.sort(key=lambda l:(round(l['bbox'][1],1),l['bbox'][0]))
        left=min(l['bbox'][0] for l in lines)
        groups=[];current=[];previous=None
        for line in lines:
            y=line['bbox'][1]
            if previous is not None and y-previous>30:
                groups.append(current);current=[]
            if previous is not None and current and y-previous>18:
                current.append('')
            font=next(s for s in line['spans'] if 'Cousine' in s['font'] or 'Courier' in s['font'])
            indent=max(0,round((line['bbox'][0]-left)/(font['size']*.6)))
            current.append(' '*indent+''.join(s['text'] for s in line['spans']))
            previous=y
        if current:
            groups.append(current)
        html.append(f'<details class="card" style="margin:12px 0"><summary>Printed page {idx-40} · PDF page {idx+1} · Code excerpts</summary>')
        for group in groups:
            html.append('<div class="code-box"><div class="code-head"><span>Book excerpt · p. '+str(idx-40)+'</span></div><pre><code>'+escape('\n'.join(group))+'</code></pre></div>')
        html.append('</details>')
    return ''.join(html),count
