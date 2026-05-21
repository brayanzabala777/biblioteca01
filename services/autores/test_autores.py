from conexion import *
import pytest  

class Test_autores:

    def setup_class(self):
        # Preparación del entorno de las pruebas
        self.url = "http://localhost:5082/autores"
        idAutor = "001"
        nombre = "Gabriel García Márquez"
        email = "marquez.garcia@márquez.com"
        idPais = "PR"
        sql = f"INSERT INTO autores (idAutor,nombre,email,idPais) VALUES ('{idAutor}','{nombre}','{email}','{idPais}')"
        mi_cursor.execute(sql)
        mi_db.commit()

    def teardown_class(self):
        sql = f"DELETE FROM autores WHERE idAutor='001'"
        mi_cursor.execute(sql)
        mi_db.commit()

    def test_lista_autores(self):
        esperado = "autores"
        calculado = requests.get(self.url)
        assert calculado.status_code == 200
        assert calculado.json()["mensaje"]==esperado

    @pytest.mark.parametrize(
        ["nuevo_entrada","esperado_entrada"],
        [({"idAutor":"002","nombre":"Autor Prueba","email":"prueba@gmail.com","idPais":"ES"},"Autor agregado con éxito"),
        ({"idAutor":"001","nombre":"Gabriel García Márquez","email":"marquez.garcia@márquez.com","idPais":"PR"},"Id de autor ya existe")]
    )
    def test_agregar(self,nuevo_entrada,esperado_entrada):
        idAutor = nuevo_entrada["idAutor"]
        nombre = nuevo_entrada["nombre"]
        email = nuevo_entrada["email"]
        idPais = nuevo_entrada["idPais"]
        calculado = requests.post(self.url,json=nuevo_entrada)
        assert calculado.status_code == 200
        assert esperado_entrada == calculado.json()["mensaje"]

    @pytest.mark.parametrize(
        ["id_entrada","esperado_entrada"],
        [("001","Autor encontrado"),
        ("009","Id no encontrado")]
    )
    def test_busqueda(self,id_entrada,esperado_entrada):
        idAutor = id_entrada
        esperado = esperado_entrada
        calculado = requests.get(f"{self.url}/{idAutor}")
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

    def test_modifica1(self):
        idAutor = "001"
        nombre = "Gabriel García Márquez Modificado"
        email = "marquez.garcia.modificado@márquez.com"
        idPais = "PR"
        nuevo = {"idAutor":idAutor,"nombre":nombre,"email":email,"idPais":idPais}
        esperado = "Autor modificado con éxito"
        calculado = requests.put(f"{self.url}/{idAutor}",json=nuevo)
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

        sql = f"SELECT * FROM autores WHERE idAutor='{idAutor}'"
        mi_cursor.execute(sql)
        datos = mi_cursor.fetchall()[0]
        assert nombre==datos[1] and email==datos[2] and idPais==datos[3]

    def test_modifica2(self):
        idAutor = "009"
        nombre = "Autor de Prueba Modificado"
        email = "prueba.modificada@example.com"
        idPais = "PR"
        nuevo = {"idAutor":idAutor,"nombre":nombre,"email":email,"idPais":idPais}
        esperado = "Autor no existe"
        calculado = requests.put(f"{self.url}/{idAutor}",json=nuevo)
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]
        
    @pytest.mark.parametrize(
        ["id_entrada","esperado_entrada"],
        [("001","Autor eliminado con éxito!"),
         ("009","Autor no existe")]
    )
    def test_elimina(self,id_entrada,esperado_entrada):
        idAutor = id_entrada
        esperado = esperado_entrada
        calculado = requests.delete(f"{self.url}/{idAutor}")
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]
        sql = f"SELECT * FROM autores WHERE idAutor='{idAutor}'"
        mi_cursor.execute(sql)
        datos = mi_cursor.fetchall()
        mi_db.commit()
        assert len(datos)==0

    