import importlib.util,json,sys,os
src=sys.argv[1]; spec=importlib.util.spec_from_file_location("b",src); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ziel=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(src))),os.path.basename(src).replace("b","batch",1).replace(".py",".json"))
json.dump(m.B,open(ziel,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print(ziel,len(m.B))
