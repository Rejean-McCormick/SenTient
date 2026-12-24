"""Observe the pinned pure Skope normalizer without importing its service."""
import ast,re,unicodedata
from .contracts import require
def native_normalizer(path,name):
    """Load only the owner function body, not the producer CLI/module."""
    source=path.read_text(encoding='utf-8-sig');tree=ast.parse(source)
    fs=[n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name==name]
    require(len(fs)==1,'normalizer not unique: '+str(path))
    f=fs[0]; f.decorator_list=[];f.returns=None
    for arg in f.args.args+f.args.kwonlyargs:arg.annotation=None
    # Source is the owner's local checkout. Limit evaluated AST to pure functions.
    for n in ast.walk(f):
        require(not isinstance(n,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.With,ast.AsyncWith,ast.ClassDef,ast.Delete)), 'normalizer not a standalone pure function')
        if isinstance(n,ast.Attribute):require(not n.attr.startswith('_'),'private attribute refused')
        if isinstance(n,ast.Call):
            c=n.func
            if isinstance(c,ast.Name):require(c.id in {'str','len','range','ord','chr','isinstance','bool','list','tuple','set','any','all','filter','map','min','max'},'unsupported normalizer call '+c.id)
            elif isinstance(c,ast.Attribute):require(c.attr in {'normalize','combining','category','sub','strip','lstrip','rstrip','casefold','lower','upper','join','split','replace','isalnum','isalpha','isspace','translate','maketrans','startswith','endswith'},'unsupported normalizer method '+c.attr)
            else:raise ValueError('unsupported normalizer call')
    env={'__builtins__':{k:getattr(__import__('builtins'),k) for k in ('str','len','range','ord','chr','isinstance','bool','list','tuple','set','any','all','filter','map','min','max')},'unicodedata':unicodedata,'re':re}
    # annotations on function body may refer to these limited builtins; owner global
    # constants not supported -> explicit route failure, not guessed normalization.
    # Load literal and compiled-regex constants only, from the same source.
    for n in tree.body:
        if isinstance(n,ast.Assign) and all(isinstance(t,ast.Name) for t in n.targets):
            try:v=ast.literal_eval(n.value)
            except Exception:
                v=None
                if isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Name) and n.value.func.value.id=='re' and n.value.func.attr=='compile' and len(n.value.args)==1 and not n.value.keywords:
                    try:v=re.compile(ast.literal_eval(n.value.args[0]))
                    except Exception:pass
                if v is None:continue
            for t in n.targets:
                if t.id not in {'__builtins__','unicodedata','re'}:env[t.id]=v
    exec(compile(ast.fix_missing_locations(ast.Module(body=[f],type_ignores=[])),str(path),'exec'),env)
    fn=env[name]
    for v in ('Émma','  côte / Côte ','L’œuvre','L\'oeuvre','New York'):
        require(isinstance(fn(v),str),'normalizer returned non-text')
    return fn



def skope_normalizer(path):
    """Single shared owner index normalization entry point."""
    return native_normalizer(path, '_norm')
