import argparse, html.parser
from pathlib import Path

class Checker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.findings=[]; self.labels=set(); self.inputs=[]; self.headings=[]; self.has_lang=False; self.pending=[]
        self.id_lines = {}
    def add(self,rule,message,severity="error"): self.findings.append({"line":self.getpos()[0],"severity":severity,"rule":rule,"message":message})
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); line=self.getpos()[0]
        ident = a.get("id")
        if ident:
            if ident in self.id_lines:
                self.add("duplicate-id", f"ID first used on line {self.id_lines[ident]} must be unique.")
            else:
                self.id_lines[ident] = line
        if tag=="html": self.has_lang=bool(a.get("lang"))
        if tag=="img" and "alt" not in a: self.add("image-alt","Image needs meaningful alt text or alt=\"\".")
        if tag=="label" and a.get("for"): self.labels.add(a["for"])
        if tag in ("input","select","textarea") and a.get("type")!="hidden" and not a.get("aria-label") and not a.get("aria-labelledby"): self.inputs.append((line,a.get("id")))
        if tag in ("a","button"): self.pending.append({"tag":tag,"line":line,"has_name":bool(a.get("aria-label") or a.get("title")),"depth":1})
        elif self.pending: self.pending[-1]["depth"]+=1
        if tag in {f"h{i}" for i in range(1,7)}: self.headings.append((line,int(tag[1])))
    def handle_data(self,data):
        if self.pending and data.strip(): self.pending[-1]["has_name"]=True
    def handle_endtag(self,tag):
        if self.pending:
            self.pending[-1]["depth"]-=1
            if self.pending[-1]["tag"]==tag and self.pending[-1]["depth"]==0:
                item=self.pending.pop()
                if not item["has_name"]: self.findings.append({"line":item["line"],"severity":"error","rule":"empty-control","message":f"{tag} needs an accessible name."})
    def finish(self):
        if not self.has_lang: self.findings.append({"line":1,"severity":"error","rule":"document-language","message":"Add lang to the html element."})
        for line,ident in self.inputs:
            if not ident or ident not in self.labels: self.findings.append({"line":line,"severity":"error","rule":"form-label","message":"Form control needs a matching label or ARIA label."})
        for (line1,a),(line2,b) in zip(self.headings,self.headings[1:]):
            if b>a+1: self.findings.append({"line":line2,"severity":"warning","rule":"heading-order","message":f"Heading jumps from h{a} to h{b}."})
        return sorted(self.findings,key=lambda x:x["line"])
def check(path):
    parser=Checker(); parser.feed(Path(path).read_text(errors="replace")); return parser.finish()
def markdown(rows): return "# HTML Accessibility Check\n\n"+("\n".join(f"- **{x['severity'].upper()}** line {x['line']} `{x['rule']}` — {x['message']}" for x in rows) or "✅ No checked accessibility regressions.")+"\n"
def main(argv=None):
    p=argparse.ArgumentParser(description="Check common static HTML accessibility issues"); p.add_argument("html"); p.add_argument("--output","-o")
    a=p.parse_args(argv); rows=check(a.html); text=markdown(rows); Path(a.output).write_text(text) if a.output else print(text); return 1 if any(x["severity"]=="error" for x in rows) else 0
if __name__ == "__main__": raise SystemExit(main())
