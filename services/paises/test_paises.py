from conexion import *
import pytest

class Test_paises:

    def setup_class(self):
        self.url = "http://localhost:5083/paises"
        idPais = "PR"
        nom = "Paris"
        cont = "europa"
        sql = f"INSERT INTO paises (idPais,nombre,continente) VALUES ('{idPais}','{nom}','{cont}')"
        mi_cursor.execute(sql)
        mi_db.commit()

    def teardown_class(self):
        sql = f"DELETE FROM paises WHERE idPais='PR'"
        mi_cursor.execute(sql)
        mi_db.commit()


    def test_lista_paises(self):
        esperado = "paises"
        # Ejecutar la prueba
        calculado = requests.get(self.url)
        # Verificación
        assert calculado.status_code == 200
        assert calculado.json()["mensaje"]==esperado

    @pytest.mark.parametrize(
        ["nuevo_entrada","esperado_entrada"],
        [({"idPais":"BR","nombre":"Brasil","continente":"America"},"País agregado con éxito"),
        ({"idPais":"PR","nombre":"Paris","continente":"Europa"},"Id de país ya existe")]
    )
    def test_agregar(self,nuevo_entrada,esperado_entrada):
        calculado = requests.post(self.url,json=nuevo_entrada)
        assert calculado.status_code == 200
        assert esperado_entrada == calculado.json()["mensaje"]

    @pytest.mark.parametrize(
        ["id_entrada","esperado_entrada"],
        [("PR","País encontrado"),
        ("CO","Id no encontrado")]
    )
    def test_busqueda(self,id_entrada,esperado_entrada):
        idPais = id_entrada
        esperado = esperado_entrada
        calculado = requests.get(f"{self.url}/{idPais}")
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

    def test_modifica1(self):
        idPais = "P"
        nombre = "Paris Modificado"
        continente = "europa"
        nuevo = {"idPais":idPais,"nombre":nombre,"continente":continente}
        esperado = "País modificado con éxito"
        calculado = requests.put(f"{self.url}/{idPais}",json=nuevo)
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

        sql = f"SELECT * FROM paises WHERE idPais='{idPais}'"
        mi_cursor.execute(sql)
        datos = mi_cursor.fetchall()[0]
        assert nombre==datos[1] and continente==datos[2]

    def test_modifica2(self):
        idPais = "CO"
        nombre = "País de Prueba Modificado"
        continente = "America"
        nuevo = {"idPais":idPais,"nombre":nombre,"continente":continente}
        esperado = "País no existe"
        calculado = requests.put(f"{self.url}/{idPais}",json=nuevo)
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]

    @pytest.mark.parametrize(
        ["id_entrada","esperado_entrada"],
        [("PR","País eliminado con éxito!"),
        ("CO","País no existe")]
    )
    def test_elimina(self,id_entrada,esperado_entrada):
        idPais = id_entrada
        esperado = esperado_entrada
        # Ejecutar la prueba
        calculado = requests.delete(f"{self.url}/{idPais}")
        # Verificar la prueba
        assert calculado.status_code == 200
        assert esperado == calculado.json()["mensaje"]
        sql = f"SELECT * FROM paises WHERE idPais='{idPais}'"
        mi_db.commit()
        mi_cursor.execute(sql)
        datos = mi_cursor.fetchall()
        assert len(datos)==0
