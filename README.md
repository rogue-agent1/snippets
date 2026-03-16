# snippets
Code snippet manager with tags, search, clipboard copy, and export.
```bash
echo 'print("hello")' | python snippets.py add "Hello World" -l python -t basics
python snippets.py list -l python
python snippets.py get 1 --copy
python snippets.py search "hello"
python snippets.py export > snippets.md
```
## Zero dependencies. Python 3.6+.
