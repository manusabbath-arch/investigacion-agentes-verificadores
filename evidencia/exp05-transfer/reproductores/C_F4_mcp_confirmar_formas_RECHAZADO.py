import importlib.util
import sys

SNAP = "/home/mamba/.hermes/cache/scratch/exp05/snap/mcp-uruguay/evals"
sys.path.insert(0, SNAP)

spec = importlib.util.spec_from_file_location("confirmar", f"{SNAP}/confirmar.py")
confirmar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(confirmar)

print("__file__:", confirmar.__file__)
assert confirmar.__file__.startswith(
    "/home/mamba/.hermes/cache/scratch/exp05/snap/"
), "el venv editable esta sombreando el snapshot"

# Contrato (evals/preguntas.json:611): la pregunta cedula-invalida espera una
# respuesta que case con  "patron": "^(no|invalida)\\b"  -> "no" O "invalida".
# formas() tiene que producir formas que permitan confirmar cualquiera de las
# dos alternativas contra la fuente.
pregunta = {"tipo": "texto", "patron": "^(no|invalida)\\b", "esperado": None}
buscadas = confirmar.formas(pregunta)
print("formas producidas:", buscadas)

texto_fuente = "la cedula es invalida"  # valido segun la segunda alternativa
encontrado = any(confirmar.aparece(f, texto_fuente) for f in buscadas)
print("aparece la alternativa 'invalida' en la fuente:", encontrado)

assert encontrado, (
    "DEFECTO: formas() descarta la alternativa 'invalida' del patron "
    "^(no|invalida)\\b y no confirma una respuesta valida"
)
