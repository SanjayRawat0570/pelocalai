import importlib
try:
    importlib.import_module('main')
    print('Imported main successfully')
except Exception as e:
    import traceback
    traceback.print_exc()
    print('IMPORT ERROR:', e)
