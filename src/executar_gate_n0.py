"""Executa a receita N0 somente para fixture autoral fixa; nenhum código remoto ou desconhecido.
Usa fonte pública MOTRIZ 0.4.0 previamente auditada e fixada por blob Git.
Não toca catálogo produtivo. Sem rede, Nerael ou comandos arbitrários.
"""
from __future__ import annotations
import argparse, ast, hashlib, json, os, shutil, sqlite3, sys, tempfile
from pathlib import Path
from fabrica import planejar

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/"exemplos"/"gate_n0"
SOURCE="motor_triangular.py"
SOURCE_SHA="6ec8c2833b64f35298fdab57c8227ea06e57814d492893cd51bf1e30306794f9"
LICENSE_SHA="b33dc0f958b9d47ca2da26cbd3b35cf1669b86d549f87c400c70db1aed842764"
MOTRIZ_COMMIT="b7d5206a0f1d61c960220101b72b2efe4ba90fc2"
MOTRIZ_FILES={"motriz/provas.py":"0a3ffb1267024fb11fe751497df16eec16d40f1f","motriz/contrato.py":"978752af4898415cc0e3d9a3db6a1899247edd1c","motriz/__init__.py":"df43a8751fde231fc9c19b8b153064313dec7ca8","motriz/executor.py":"158f395244927d7bbe4307f9152867607b27f71a","motriz/banco.py":"2b4b2d96906c54effdfface47a1d00299bf2ef9e","motriz/extrator.py":"b455c5d06f2140e5abb7521ff7a6a9e3a37233ed","motriz/automatico.py":"a8db0384399bb3a6cb37da757b9c0e32f5ee9d85","motriz/design.py":"e8c72bd56a68942ae0d54ce4574564c114854757","motriz/glifos.json":"1ca9b9b9a2c84b389b468c4c054cbb0f5e548f0f"}
MARKER="receita-n0-candidata/1\n"
PROGRAM="fixture-n0"
MEDICAO_NS=[0,1,10000]+[17*i+3 for i in range(100)]
_AUDIT_KIT=None
VERSION="0.1.0"
SLUG="fixturen0-motor-triangular"
STEPS=(
 "baixar para o disco E","conferir SHA-256","rodar o MOTRIZ","ligar módulo automaticamente",
 "passar na prova do MOTRIZ","medir contra referência","documentar no padrão ESCRIBA","pôr na árvore")
ACTIONS=[
 ("baixar para o disco E",["endereço"],["pacote"],2),
 ("conferir SHA-256",["pacote"],["pacote conferido"],1),
 ("ler a licença",["pacote conferido"],["licença conhecida"],1),
 ("rodar o MOTRIZ",["pacote conferido"],["módulos candidatos"],3),
 ("ligar módulo automaticamente",["módulos candidatos","licença permissiva","módulo puro"],["motor escrito"],2),
 ("estudar o algoritmo",["pacote conferido","licença conhecida"],["ideia entendida"],3),
 ("escrever do zero",["ideia entendida"],["motor escrito"],5),
 ("medir contra referência",["motor escrito"],["número medido"],3),
 ("passar na prova do MOTRIZ",["motor escrito"],["prova aprovada"],1),
 ("documentar no padrão ESCRIBA",["número medido","prova aprovada"],["ficha pronta"],2),
 ("pôr na árvore",["ficha pronta"],["motor na árvore"],1)
]
def plano(puro):
    inicio=["endereço","licença permissiva","módulo puro"] if puro else ["endereço"]
    return planejar(dict(inicio=inicio,objetivo=["motor na árvore"],acoes=[dict(nome=n,requer=r,acrescenta=s,custo=c) for n,r,s,c in ACTIONS]))
def canonical(data): return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def sha(raw): return hashlib.sha256(raw).hexdigest()
def git_blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read_regular(p):
    p=Path(p)
    if p.is_symlink() or not p.is_file(): raise ValueError("arquivo regular exigido")
    if p.stat().st_size>2*1024*1024:raise ValueError("arquivo fora do orçamento")
    return p.read_bytes()
def write_json(path,obj):path.write_bytes(canonical(obj)+b"\n")
def ensure_workspace(p):
    p=Path(p).absolute()
    if p.is_symlink() or any(x.is_symlink() for x in p.parents):raise ValueError("workspace com link recusado")
    p=p.resolve()
    p.mkdir(parents=True,exist_ok=True)
    m=p/".gate_n0_receita"
    if not m.exists():
        if any(p.iterdir()):raise ValueError("use pasta nova e vazia; nunca perfil produtivo")
        m.write_text(MARKER,encoding="utf-8")
    if read_regular(m).decode()!=MARKER:raise ValueError("workspace não reconhecido")
    allowed={".gate_n0_receita","dados","motores","rollback"}
    if any(x.name not in allowed and not x.name.startswith(".stage-") for x in p.iterdir()):raise ValueError("workspace contém itens não autorizados")
    for x in (p/"dados",p/"motores",p/"rollback"):
        if x.is_symlink():raise ValueError("link recusado")
    db=p/"dados"/"motriz.db"
    if db.is_symlink():raise ValueError("banco link recusado")
    return p
def audited_motriz(p):
    global _AUDIT_KIT
    p=Path(p).resolve(); pinned={}
    for rel,expected in MOTRIZ_FILES.items():
        f=p/rel
        if f.is_symlink() or f.parent.is_symlink():raise ValueError("link recusado em fonte MOTRIZ")
        raw=read_regular(f)
        if git_blob(raw)!=expected:raise ValueError("MOTRIZ não corresponde ao pin: "+rel)
        pinned[rel]=raw
    # Never run from caller's checkout: materialize only pinned files into a fresh owned directory.
    # In particular, an existing __pycache__ or unrelated module cannot shadow the audited package.
    if _AUDIT_KIT is None:
        _AUDIT_KIT=tempfile.TemporaryDirectory(prefix="motriz-pinado-")
        kit=Path(_AUDIT_KIT.name)
        for rel,raw in pinned.items():
            f=kit/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
    else:kit=Path(_AUDIT_KIT.name)
    if {x.relative_to(kit).as_posix() for x in kit.rglob("*") if x.is_file()}!=set(pinned):raise ValueError("kit contém arquivo não pinado")
    if any(read_regular(kit/r)!=raw for r,raw in pinned.items()):raise ValueError("kit alterado")
    if "motriz" in sys.modules and Path(sys.modules["motriz"].__file__).resolve()!=kit/"motriz"/"__init__.py":raise ValueError("MOTRIZ já carregado de outra origem")
    sys.path.insert(0,str(kit));sys.dont_write_bytecode=True
    from motriz import extrator as X, contrato as C, provas as P
    from motriz.banco import Banco
    return X,C,P,Banco
def verified_fixture():
    raw,lic=read_regular(FIXTURE/SOURCE),read_regular(FIXTURE/"LICENSE.txt")
    if sha(raw)!=SOURCE_SHA or sha(lic)!=LICENSE_SHA:raise ValueError("fixture/ licença não corresponde ao pin")
    tree=ast.parse(raw)
    if any(isinstance(n,(ast.Import,ast.ImportFrom,ast.Attribute,ast.With,ast.Global,ast.Nonlocal,ast.Lambda)) for n in ast.walk(tree)):raise ValueError("fixture não pura")
    if tuple(n.name for n in tree.body if isinstance(n,ast.FunctionDef))!=("validar_n","calcular_triangular","limites_motor"):raise ValueError("funções inesperadas")
    return raw,lic
def artifact_hashes(p):
    files={}
    for f in sorted(p.rglob("*")):
        if f.is_symlink():raise ValueError("link em artefato")
        if f.is_file() and f.name!="recibo_execucao.json":
            files[f.relative_to(p).as_posix()]=sha(read_regular(f))
    return files
def expected(n):return sum(range(1,n+1))
def receipt_verifier(p,db,check_status="candidata"):
    if p.is_symlink() or any(x.is_symlink() for x in p.parents):raise ValueError("caminho de recibo com link recusado")
    expected_rel=Path("rollback" if check_status=="revertida" else "motores")/SLUG/VERSION
    if check_status not in ("candidata","revertida") or p!=Path(db.caminho).parent.parent/expected_rel:raise ValueError("caminho de evidência não é o da fixture")
    record=json.loads(read_regular(p/"recibo_execucao.json"))
    if record.get("slug")!=SLUG or record.get("versao")!=VERSION:raise ValueError("identidade de fixture divergente")
    if record.get("motriz_commit")!=MOTRIZ_COMMIT or record.get("fonte_sha256")!=SOURCE_SHA or record.get("licenca_sha256")!=LICENSE_SHA or record.get("estado_publicacao")!="candidato":raise ValueError("origem ou estado do recibo divergente")
    if record["artefatos_sha256"]!=artifact_hashes(p):raise ValueError("artefato adulterado")
    if record["artefatos_sha256"].get("fonte/"+SOURCE)!=SOURCE_SHA or record["artefatos_sha256"].get("LICENSE.txt")!=LICENSE_SHA:raise ValueError("fonte/licença divergente")
    if [x["etapa"] for x in record["etapas"]]!=list(STEPS) or not all(x["ok"] for x in record["etapas"]):raise ValueError("etapas incompletas")
    if [x["n"] for x in record["medicoes"]]!=MEDICAO_NS or any(type(x["resultado"]) is not int or x["resultado"]!=expected(x["n"]) or x["referencia"]!=expected(x["n"]) for x in record["medicoes"]):raise ValueError("referência independente divergente")
    prova=json.loads(read_regular(p/"prova_de_fabrica.json"))
    if not prova["aprovado"] or not all(x["ok"] is True for x in prova["provas"]):raise ValueError("portão não aprovado")
    rows=db.q("SELECT v.estado,v.pasta,v.nota,m.versao_ativa FROM versoes v JOIN motores m ON m.slug=v.slug WHERE v.slug=? AND v.versao=?",(record["slug"],VERSION))
    if check_status not in ("candidata","revertida") or len(rows)!=1 or rows[0]["estado"]!=check_status or rows[0]["versao_ativa"] is not None or rows[0]["nota"]!=sha(read_regular(p/"recibo_execucao.json")):raise ValueError("registro inexistente ou não candidato")
    if rows[0]["pasta"]!=expected_rel.as_posix():raise ValueError("caminho catalogado divergente")
    pr=db.q("SELECT aprovado,resultado FROM provas WHERE slug=? AND versao=?",(record["slug"],VERSION))
    if len(pr)!=1 or pr[0]["aprovado"]!=1 or json.loads(pr[0]["resultado"])!=prova:raise ValueError("prova registrada divergente")
    return record
def execute(workspace,motriz_source,fail_at=None):
    workspace=ensure_workspace(workspace);X,C,P,Banco=audited_motriz(motriz_source)
    source,license=verified_fixture()
    pure=plano(True);nonpure=plano(False)
    if pure["passos"]!=list(STEPS) or pure["estado"]!="simulada_nao_executada" or len(nonpure["passos"])!=9:raise ValueError("plano não corresponde à receita")
    db=Banco(str(workspace/"dados"/"motriz.db"))
    try:
        reg=db.q("SELECT slug,pasta,estado FROM versoes")
        if reg:
            if len(reg)!=1:raise ValueError("catálogo isolado não contém apenas fixture")
            row=reg[0];p=workspace/row["pasta"]
            if row["estado"]=="revertida":return {"status":"revertida","recibo":receipt_verifier(p,db,"revertida")}
            return {"status":"idempotente","recibo":receipt_verifier(p,db)}
        stage=Path(tempfile.mkdtemp(prefix=".stage-",dir=workspace));target=None;moved=False
        etapas=[]
        def step(i,evidence):
            etapas.append({"etapa":STEPS[i],"ok":True,"evidencia":evidence})
            if fail_at==i+1:raise RuntimeError("falha injetada na etapa "+str(i+1))
        try:
            inputdir=stage/"origem";inputdir.mkdir()
            (inputdir/SOURCE).write_bytes(source);(inputdir/"LICENSE.txt").write_bytes(license)
            step(0,{"modo":"aquisição de fixture local (substitui download/disco E; não realizada transferência remota)"})
            if sha(read_regular(inputdir/SOURCE))!=SOURCE_SHA or sha(read_regular(inputdir/"LICENSE.txt"))!=LICENSE_SHA:raise ValueError("hash divergente")
            step(1,{"sha256":SOURCE_SHA,"licenca":"MIT","licenca_sha256":LICENSE_SHA,"pin_preestabelecido":True})
            scan=X.varrer_programa(str(inputdir),limite_s=5,max_arquivos=2);mods=X.candidatos(scan)
            if len(mods)!=1 or mods[0]["arquivo"]!=SOURCE or mods[0]["imports"] or mods[0]["ui"]:raise ValueError("extrator não confirmou fixture pura")
            step(2,{"motriz":"0.4.0","commit":MOTRIZ_COMMIT,"modulos":scan["total"],"selecionados":len(mods),"funcao":X._funcao_principal(mods[0])["nome"]})
            sl,c=X.extrair(PROGRAM,str(inputdir),mods[0],str(stage/"motores"),banco=None)
            p=stage/"motores"/sl/VERSION
            if sl!=SLUG or c["funcao_principal"]!="calcular_triangular" or sha(read_regular(p/"fonte"/SOURCE))!=SOURCE_SHA:raise ValueError("extração divergente")
            (p/"LICENSE.txt").write_bytes(license)
            c.update({"licenca":"MIT","origem":"extraido","sandbox":True,"nota_versao":"fixture autoral - somente candidata",
                      "entradas":[{"nome":"n","tipo":"numero","obrigatorio":True}],"saidas":[{"nome":"resultado","tipo":"inteiro"}],
                      "exemplos":[{"entrada":{"n":n},"esperado":{"resultado":expected(n)}} for n in (0,1,2,5,10,100)],
                      "limites":{"ms_por_chamada":500,"memoria_mb":128,"rede":False},"capacidade_autorizada":"somente fixture"})
            C.gravar(str(p),c)
            ok,msg=X.gerar_adaptador(str(p),guarda=True)
            if not ok:raise ValueError("adaptador falhou")
            adapter_sha=sha(read_regular(p/"motor.py"));step(3,{"adaptador_real":True,"sha256":adapter_sha,"guarda":True})
            # The only executable under this isolated directory is the pinned author fixture with exact generated adapter.
            if sha(read_regular(p/"fonte"/SOURCE))!=SOURCE_SHA or sha(read_regular(p/"motor.py"))!=adapter_sha:raise ValueError("fonte/adapter alterado")
            pr=P.rodar_provas(str(p))
            if not pr["aprovado"] or not all(x["ok"] is True for x in pr["provas"]):raise ValueError("MOTRIZ reprovou fixture")
            write_json(p/"prova_de_fabrica.json",pr)
            step(4,{"provas":len(pr["provas"]),"aprovadas":sum(x["ok"] is True for x in pr["provas"])})
            ns=MEDICAO_NS
            if sha(read_regular(p/"motor.py"))!=adapter_sha or sha(read_regular(p/"fonte"/SOURCE))!=SOURCE_SHA:raise ValueError("fonte/adapter alterado")
            rr=C.rodar(str(p),[{"entrada":{"n":n},"parametros":{}} for n in ns]);rows=rr.get("resultados",[])
            if len(rows)!=len(ns):raise ValueError("lote incompleto")
            measurements=[]
            for n,row in zip(ns,rows):
                val=row.get("saida",{}).get("resultado");e=expected(n)
                if row.get("ok") is not True or type(val) is not int or val!=e:raise ValueError("referência independente falhou")
                measurements.append({"n":n,"resultado":val,"referencia":e})
            step(5,{"casos":len(measurements),"exatos":len(measurements),"referencia":"soma iterativa independente"})
            (p/"FICHA_TECNICA.md").write_text("# Motor triangular — fixture autora, MIT\n\nSoma de 1..n. Entrada inteira 0..10000; saída inteira. Origem fixada por SHA-256; adaptador e prova do MOTRIZ 0.4.0. 103 comparações por soma independente. Candidato sem ativação. Ficha textual compatível com itens mínimos; não homologada no ESCRIBA.\n",encoding="utf-8")
            step(6,{"ficha":"FICHA_TECNICA.md","contrato":"motor.json","licenca":"LICENSE.txt","escriba_homologado":False})
            # Final step certificate is accepted only when transaction + independent verifier agree.
            etapas.append({"etapa":STEPS[7],"ok":True,"evidencia":{"registro":"Banco SQLite real MOTRIZ / esquema 0.4.0","estado":"candidata","ativa":False}})
            recibo={"schema":"receita-n0-executada/1","slug":sl,"versao":VERSION,"estado_publicacao":"candidato","politica":"execucao_benigna_fixture","motriz_commit":MOTRIZ_COMMIT,
                    "fonte_sha256":SOURCE_SHA,"licenca_sha256":LICENSE_SHA,"plano_original":pure,"plano_alternativo_simulado":nonpure,"etapas":etapas,"medicoes":measurements,"artefatos_sha256":artifact_hashes(p)}
            write_json(p/"recibo_execucao.json",recibo)
            target=workspace/"motores"/sl/VERSION;target.parent.mkdir(parents=True,exist_ok=True)
            if target.parent.is_symlink() or target.exists():raise ValueError("destino já existe")
            db.con.execute("BEGIN IMMEDIATE")
            if db.q("SELECT 1 FROM versoes"):raise ValueError("registro concorrente")
            p.rename(target);moved=True
            if fail_at==8:raise RuntimeError("falha injetada após mover artefatos, antes de commit")
            from time import time
            now=time(); j=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True)
            # Exact public Banco schema; transaction wraps the same rows as registrar(), without automatic activation.
            db.con.execute("INSERT INTO motores VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",(sl,c["nome"],c["categoria"],c["descricao"],"extraido",j([]),None,"",j({}),"candidata",PROGRAM,now,now))
            db.con.execute("INSERT INTO versoes VALUES(?,?,?,?,?,?,?,?)",(sl,VERSION,"candidata",target.relative_to(workspace).as_posix(),j(c),j({}),sha(read_regular(target/"recibo_execucao.json")),now))
            db.con.execute("INSERT INTO provas(slug,versao,quando,resultado,aprovado) VALUES(?,?,?,?,?)",(sl,VERSION,now,j(pr),1))
            motor_id=db.con.execute("INSERT INTO nos(tipo,nome,dados,peso,criado) VALUES(?,?,?,?,?)",("motor",c["nome"],j({"slug":sl,"estado":"candidata"}),1,now)).lastrowid
            prog_id=db.con.execute("INSERT INTO nos(tipo,nome,dados,peso,criado) VALUES(?,?,?,?,?)",("programa",PROGRAM,j({"fixture":True}),1,now)).lastrowid
            db.con.execute("INSERT INTO arestas VALUES(?,?,?,?,?)",(prog_id,motor_id,"contém_motor_candidato",1,now))
            db.con.execute("INSERT INTO diario(quando,slug,texto) VALUES(?,?,?)",(now,sl,"receita N0 candidata com recibo verificado"))
            verified=receipt_verifier(target,db)
            if fail_at==9:raise RuntimeError("falha injetada após escrever linhas, antes do commit")
            db.con.commit();moved=False
            return {"status":"executada_candidata","recibo":verified}
        except BaseException:
            db.con.rollback()
            if moved:target.rename(p);moved=False
            raise
        finally:
            # Deletes only the fresh owned staging directory, never workspace or external files.
            if stage.exists():shutil.rmtree(stage)
    finally: db.con.close()
def verify(workspace,motriz_source):
    # Independent verification is read-only, and doesn't create a missing workspace/database.
    workspace=Path(workspace).absolute()
    if workspace.is_symlink() or any(p.is_symlink() for p in workspace.parents):raise ValueError("link recusado")
    workspace=workspace.resolve()
    if read_regular(workspace/".gate_n0_receita").decode()!=MARKER:raise ValueError("workspace não reconhecido")
    dbpath=workspace/"dados"/"motriz.db"
    if not dbpath.is_file() or dbpath.is_symlink() or dbpath.parent.is_symlink():raise ValueError("catálogo isolado ausente")
    # Verify pinned source bytes separately, without importing arbitrary code during audit.
    source=Path(motriz_source).resolve()
    for rel,digest in MOTRIZ_FILES.items():
        if git_blob(read_regular(source/rel))!=digest:raise ValueError("fonte MOTRIZ divergente")
    class ReadCatalog:
        caminho=str(dbpath)
        def __init__(self):
            self.con=sqlite3.connect(dbpath.as_uri()+"?mode=ro",uri=True)
            self.con.row_factory=sqlite3.Row
        def q(self,sql,args=()):return [dict(r) for r in self.con.execute(sql,args)]
    db=ReadCatalog()
    try:
        rows=db.q("SELECT pasta,estado FROM versoes")
        if len(rows)!=1:raise ValueError("registro ausente/ambíguo")
        row=rows[0];p=workspace/row["pasta"]
        return receipt_verifier(p,db,row["estado"])
    finally:db.con.close()
def rollback(workspace,motriz_source):
    workspace=ensure_workspace(workspace);_,_,_,Banco=audited_motriz(motriz_source);db=Banco(str(workspace/"dados"/"motriz.db"));moved=False
    try:
        rows=db.q("SELECT slug,pasta,estado FROM versoes")
        if len(rows)!=1:raise ValueError("registro ausente/ambíguo")
        row=rows[0];p=workspace/row["pasta"]
        if row["estado"]=="revertida":return receipt_verifier(p,db,"revertida")
        record=receipt_verifier(p,db)
        archive=workspace/"rollback"/row["slug"]/VERSION;archive.parent.mkdir(parents=True,exist_ok=True)
        if archive.exists() or archive.parent.is_symlink():raise ValueError("arquivo de rollback já existe")
        db.con.execute("BEGIN IMMEDIATE")
        p.rename(archive);moved=True
        db.con.execute("UPDATE versoes SET estado='revertida',pasta=? WHERE slug=? AND versao=?",(archive.relative_to(workspace).as_posix(),row["slug"],VERSION))
        db.con.execute("UPDATE motores SET estado='revertida' WHERE slug=?",(row["slug"],))
        db.con.execute("UPDATE nos SET dados=? WHERE tipo='motor' AND nome=(SELECT nome FROM motores WHERE slug=?)",(json.dumps({"slug":row["slug"],"estado":"revertida"}),row["slug"]))
        db.con.execute("UPDATE arestas SET tipo='contém_motor_revertido' WHERE tipo='contém_motor_candidato' AND destino IN (SELECT id FROM nos WHERE tipo='motor')")
        result=receipt_verifier(archive,db,"revertida");db.con.commit();moved=False
        return result
    except BaseException:
        db.con.rollback()
        if moved:archive.rename(p)
        raise
    finally:db.con.close()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("modo",choices=["executar","verificar","rollback","simular"]);ap.add_argument("--workspace");ap.add_argument("--motriz-source");args=ap.parse_args()
    if args.modo=="simular":out={"puro":plano(True),"sem_puro":plano(False)}
    else:
        if not args.workspace or not args.motriz_source:ap.error("workspace isolado e fonte MOTRIZ pinada obrigatórios")
        out={"executar":execute,"verificar":verify,"rollback":rollback}[args.modo](args.workspace,args.motriz_source)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
