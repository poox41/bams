path = os.path.dirname('__file__')


def gen_key(length=16):
    from random import choice
    numbers = "0123456789"
    letters = "qwertyuiopasdfghjklzxcvbnm"
    chars = "".join(numbers + letters + letters.upper())

    return ''.join(choice(chars) for _ in range(length))

block_cipher = pyi_crypto.PyiBlockCipher(key=gen_key())


a = Analysis(['app/app_worker.py'],
             pathex=[path],
             hiddenimports=['pymysql', 'logging.config', 'app.app_runner','sqlalchemy.ext.baked','app.scheduling.tasks','celery.worker.strategy','celery.backends','celery.backends.redis','celery.events.state','celery.app.control','celery.events','celery.worker.consumer','celery.app.events','celery.worker.autoscale','celery.worker.components','celery.concurrency.prefork','kombu.transport.redis','celery.app.amqp','celery.app.log','celery.apps.worker','celery.apps','celery.loaders.app','celery.bin.worker','celery.fixups','celery.fixups.django','celery.bin','psycopg2','gunicorn.glogging','gunicorn.workers.sync','Crypto.Math','shapely.geometry.Polygon'],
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
          name='worker',
          debug=False,
          strip=None,
          upx=True,
          console=True )
