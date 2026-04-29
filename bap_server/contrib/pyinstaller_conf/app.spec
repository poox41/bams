path = os.path.dirname('__file__')


def gen_key(length=16):
    from random import choice
    numbers = "9182736450"
    letters = "ghjklzxcvbnmqwertyuiopasdf"
    chars = "".join(numbers + letters + letters.upper())

    return ''.join(choice(chars) for _ in range(length))

block_cipher = pyi_crypto.PyiBlockCipher(key=gen_key())


a = Analysis(['app/app_runner.py'],
             pathex=[path],
             hiddenimports=['pymysql', 'logging.config', 'app.app_runner','sqlalchemy.ext.baked'],
             hookspath=None,
             cipher=block_cipher)

pyz = PYZ(a.pure)

exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [

          ],
          name='app',
          debug=False,
          strip=None,
          upx=True,
          console=True )
