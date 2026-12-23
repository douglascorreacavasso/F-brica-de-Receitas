"""Motor autoral de aritmética: soma dos números inteiros de 1 a n.
Fixture benigna, determinística, sem imports, arquivos, rede ou efeitos.
A fórmula independente de referência será soma iterativa de range.
"""


def validar_n(n):
    """Somente inteiro verdadeiro, 0..10000."""
    if type(n) is not int or not 0 <= n <= 10000:
        raise ValueError("n deve ser inteiro entre 0 e 10000")
    return n


def calcular_triangular(n):
    """Calcula soma triangular exata por fórmula fechada."""
    n = validar_n(n)
    return n * (n + 1) // 2


def limites_motor():
    """Limites explícitos usados na ficha técnica, sem executar I/O."""
    return {"min": 0, "max": 10000}
