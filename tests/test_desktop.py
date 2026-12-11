import copy, json, pytest
from desktop_core import AULAS, MODOS, cenario, processar, verificar, resumo, catalogo

@pytest.mark.parametrize('modo',list(MODOS))
def test_aulas(modo):
    d,a=cenario(modo);r=processar(modo,d)
    assert len(a[4])==3 and 0<=a[5]<3
    assert verificar(modo,d,r)
    assert not verificar(modo,d,{})
    assert resumo(modo,r)

@pytest.mark.parametrize('modo',['sintetizar','parametricas','replanejar'])
@pytest.mark.parametrize('v',[1,2])
def test_variacoes(modo,v):
    d,a=cenario(modo,v)
    assert d!=cenario(modo)[0]
    assert verificar(modo,d,processar(modo,d))

def test_catalogo_separado(tmp_path,monkeypatch):
    monkeypatch.setenv('FABRICA_DADOS',str(tmp_path))
    d,_=cenario('sintetizar');r=processar('sintetizar',d)
    assert catalogo().listar()==[]
    id1=catalogo().salvar(r);id2=catalogo().salvar(r)
    assert id1==id2 and len(catalogo().listar())==1

def test_entrada_invalida():
    with pytest.raises(ValueError):processar('sintetizar',[])
    with pytest.raises(ValueError):processar('inexistente',[])
    with pytest.raises(ValueError):processar('sintetizar','x'*2_000_001)
