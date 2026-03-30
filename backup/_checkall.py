import py_compile, sys
errors = []
for f in ['spider.py', 'rag.py', 'load_data.py', 'update.py', 'app.py', 'test.py']:
    try:
        py_compile.compile(f, doraise=True)
        print('OK  ' + f)
    except py_compile.PyCompileError as e:
        print('ERR ' + f + ': ' + str(e))
        errors.append(f)
if errors:
    print('\nFAILED: ' + str(errors))
    sys.exit(1)
else:
    print('\nAll syntax OK')
