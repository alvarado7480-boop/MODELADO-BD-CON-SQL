from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biblioteca.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

libro_genero = db.Table(
    'libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libro.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('genero.id'), primary_key=True)
)

class Autor(db.Model):
    __tablename__ = 'autor'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nacionalidad = db.Column(db.String(100), nullable=False)
    libros = db.relationship('Libro', back_populates='autor', cascade='all, delete-orphan')
    def __repr__(self):
        return f"<Autor {self.nombre}>"

class Libro(db.Model):
    __tablename__ = 'libro'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    anio = db.Column(db.Integer, nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey('autor.id'), nullable=False)
    autor = db.relationship('Autor', back_populates='libros')
    generos = db.relationship('Genero', secondary=libro_genero, back_populates='libros')
    def __repr__(self):
        return f"<Libro '{self.titulo}'>"

class Genero(db.Model):
    __tablename__ = 'genero'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)
    libros = db.relationship('Libro', secondary=libro_genero, back_populates='generos')
    def __repr__(self):
        return f"<Genero {self.nombre}>"

def init_db():
    with app.app_context():
        db.create_all()
        print("Base de datos creada (o ya existente).")

def insertar_datos():
    with app.app_context():
        if Autor.query.first() is not None:
            print("Ya hay datos en la BD. No se insertan duplicados.")
            return

        a1 = Autor(nombre="Gabriel Garcia Marquez", nacionalidad="Colombiana")
        a2 = Autor(nombre="Isaac Asimov", nacionalidad="Estadounidense")
        a3 = Autor(nombre="J.K. Rowling", nacionalidad="Britanica")

        g1 = Genero(nombre="Realismo magico")
        g2 = Genero(nombre="Ciencia ficcion")
        g3 = Genero(nombre="Fantasia")
        g4 = Genero(nombre="Aventura")

        l1 = Libro(titulo="Cien anos de soledad", anio=1967, autor=a1)
        l2 = Libro(titulo="El amor en los tiempos del colera", anio=1985, autor=a1)
        l3 = Libro(titulo="Fundacion", anio=1951, autor=a2)
        l4 = Libro(titulo="Yo, Robot", anio=1950, autor=a2)
        l5 = Libro(titulo="Harry Potter y la piedra filosofal", anio=1997, autor=a3)

        l1.generos = [g1]
        l2.generos = [g1]
        l3.generos = [g2]
        l4.generos = [g2]
        l5.generos = [g3, g4]

        db.session.add_all([a1, a2, a3, g1, g2, g3, g4, l1, l2, l3, l4, l5])
        db.session.commit()
        print("Datos insertados: 3 autores, 5 libros, 4 generos.")

def consultar_datos():
    with app.app_context():
        print("\n" + "="*50)
        print("AUTORES Y SUS LIBROS")
        for autor in Autor.query.all():
            print(f"\n{autor.nombre} ({autor.nacionalidad})")
            for libro in autor.libros:
                print(f"   -> {libro.titulo} ({libro.anio})")

        print("\n" + "="*50)
        print("GENEROS Y SUS LIBROS")
        for genero in Genero.query.all():
            print(f"\n{genero.nombre}")
            for libro in genero.libros:
                print(f"   -> {libro.titulo} - Autor: {libro.autor.nombre}")

def actualizar_datos():
    with app.app_context():
        print("\n" + "="*50)
        print("ACTUALIZAR TITULO DE UN LIBRO")
        libros = Libro.query.all()
        if not libros:
            print("No hay libros en la base de datos.")
            return
        print("Libros disponibles:")
        for libro in libros:
            print(f"  ID {libro.id} -> {libro.titulo} ({libro.anio})")
        
        try:
            libro_id = int(input("Ingresa el ID del libro a actualizar: "))
            nuevo_titulo = input("Ingresa el nuevo titulo: ").strip()
            if not nuevo_titulo:
                print("Titulo no valido. Operacion cancelada.")
                return
            
            libro = Libro.query.get(libro_id)
            if libro:
                titulo_viejo = libro.titulo
                libro.titulo = nuevo_titulo
                db.session.commit()
                print(f"Titulo actualizado: '{titulo_viejo}' -> '{libro.titulo}'")
            else:
                print(f"No existe un libro con ID {libro_id}.")
        except ValueError:
            print("ID invalido. Debe ser un numero.")

def eliminar_datos():
    with app.app_context():
        print("\n" + "="*50)
        print("ELIMINAR AUTOR (Y SUS LIBROS)")
        autores = Autor.query.all()
        if not autores:
            print("No hay autores en la base de datos.")
            return
        print("Autores disponibles:")
        for autor in autores:
            print(f"  ID {autor.id} -> {autor.nombre} (Libros: {len(autor.libros)})")
        
        try:
            autor_id = int(input("Ingresa el ID del autor a eliminar: "))
            autor = Autor.query.get(autor_id)
            if autor:
                nombre = autor.nombre
                cantidad = len(autor.libros)
                db.session.delete(autor)
                db.session.commit()
                print(f"Autor '{nombre}' eliminado junto con sus {cantidad} libro(s).")
            else:
                print(f"No existe un autor con ID {autor_id}.")
        except ValueError:
            print("ID invalido. Debe ser un numero.")

if __name__ == "__main__":
    init_db()
    insertar_datos()
    consultar_datos()
    actualizar_datos()
    eliminar_datos()
    consultar_datos()