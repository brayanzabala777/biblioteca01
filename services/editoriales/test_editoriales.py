from conexion import *
import pytest

class Test_editoriales:

    def setup_class(self):
        self.url = "http://localhost:5084/editoriales"
        idEditorial = "001"
        nombre = "Editorial Sub"
        idPais = "PR"
        sql = f"INSERT INTO editoriales (idEditorial,nombre,idPais) VALUES ('{idEditorial}','{nombre}','{idPais}')"
        mi_cursor.execute(sql)
        mi_db.commit()

    def teardown_class(self):
        sql = f"DELETE FROM editoriales WHERE idEditorial='001'"
        mi_cursor.execute(sql)
        mi_db.commit()

    def test_lista_editoriales(self):
        esperado = "editoriales"
        calculado = requests.get(self.url)
        assert calculado.status_code == 200
        assert calculado.json()["mensaje"]==esperado

    @pytest.mark.parametrize(
        ["nuevo_entrada","esperado_entrada"],
        [({"idEditorial":"002","nombre":"Editorial Prueba","idPais":"BR"},"Editorial agregada con éxito"),
        ({"idEditorial":"001","nombre":"Editorial Norma","idPais":"PR"},"Id de editorial ya existe")]
    )
    def test_agregar(self,nuevo_entrada,esperado_entrada):
        idEditorial = nuevo_entrada["idEditorial"]
        nombre = nuevo_entrada["nombre"]
        idPais = nuevo_entrada["idPais"]
        calculado = requests.post(self.url,json=nuevo_entrada)
        assert calculado.status_code == 200
        assert esperado_entrada == calculado.json()["mensaje"]

    @pytest.mark.parametrize(
        ["id_entrada","esperado_entrada"],
        [("001","Editorial encontrado"),
        ("009","Id no encontrado")]
    )
    def test_busqueda(self,id_entrada,esperado_entrada):
        idEditorial = id_entrada
        esperado = esperado_entrada
        calculado = requests.get(f"{self.url}/{idEditorial}")
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

    def test_modifica1(self):
        idEditorial = "e01"
        nombre = "Editorial Norma Modificada"
        idPais = "PR"
        nuevo = {"idEditorial":idEditorial,"nombre":nombre,"idPais":idPais}
        esperado = "Editorial modificado con éxito"
        calculado = requests.put(f"{self.url}/{idEditorial}",json=nuevo)
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

        sql = f"SELECT * FROM editoriales WHERE idEditorial='{idEditorial}'"
        mi_cursor.execute(sql)
        datos = mi_cursor.fetchall()[0]
        assert nombre==datos[1] and idPais==datos[2]

    def test_modifica2(self):
        idEditorial = "e09"
        nombre = "Editorial de Prueba Modificada"
        idPais = "PR"
        nuevo = {"idEditorial":idEditorial,"nombre":nombre,"idPais":idPais}
        esperado = "Editorial no existe"
        calculado = requests.put(f"{self.url}/{idEditorial}",json=nuevo)
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

    @pytest.mark.parametrize(
        ["id_entrada","esperado_entrada"],
        [("e01","Editorial eliminada con éxito!"),
        ("e09","Editorial no existe")]
    )
    def test_elimina(self,id_entrada,esperado_entrada):
        idEditorial = id_entrada
        esperado = esperado_entrada
        calculado = requests.delete(f"{self.url}/{idEditorial}")
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]
        sql = f"SELECT * FROM editoriales WHERE idEditorial='{idEditorial}'"
        mi_db.commit()
        mi_cursor.execute(sql)
        datos = mi_cursor.fetchall()
        assert len(datos)==0