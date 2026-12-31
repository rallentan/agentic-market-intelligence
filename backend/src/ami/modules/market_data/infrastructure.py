class Catalogue:
    def __init__(self, db):
        self.db = db

    def products(self):
        return self.db.execute("SELECT * FROM instrument ORDER BY id").fetchall()

    def hold(self, key):
        return self.db.execute("SELECT * FROM public.hold_product(%s)", (key,)).fetchone()
