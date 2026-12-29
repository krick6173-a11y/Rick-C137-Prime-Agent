import gzip, os
_HERE = os.path.dirname(os.path.abspath(__file__))
_src = gzip.decompress(open(os.path.join(_HERE, "habilidades.py.gz"), "rb").read()).decode("utf-8")
exec(compile(_src, "habilidades", "exec"), globals())
