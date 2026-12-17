
import unittest
from pathlib import Path

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion

from src.paralelo import generar_lotes
from src.paralelo import EjecucionParalela


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestParalelo(unittest.TestCase):

    def test_lotes_exactos(self):

        lotes = generar_lotes(100, 25)

        self.assertEqual(len(lotes), 4)

        self.assertEqual(lotes[0], (0, 0, 25))

        self.assertEqual(lotes[3], (3, 75, 100))

    def test_lote_incompleto(self):

        lotes = generar_lotes(23, 10)

        self.assertEqual(
            lotes,
            [
                (0, 0, 10),
                (1, 10, 20),
                (2, 20, 23)
            ]
        )

    def test_un_solo_lote(self):

        lotes = generar_lotes(5, 100)

        self.assertEqual(lotes, [(0, 0, 5)])

    def test_identificadores_jornadas(self):

        lotes = generar_lotes(23, 10)

        identificadores = []

        for lote_id, inicio, fin in lotes:

            for dia_id in range(inicio, fin):

                identificadores.append(dia_id)

        self.assertEqual(
            identificadores,
            list(range(23))
        )

    def test_contexto_spawn(self):

        configuracion = Configuracion(RUTA_JSON)

        caso = CasoDistribucion(configuracion)

        paralelo = EjecucionParalela(caso)

        try:

            self.assertEqual(
                paralelo.contexto.get_start_method(),
                "spawn"
            )

            self.assertEqual(len(paralelo.procesos), 0)

            self.assertFalse(
                paralelo.evento_cancelar.is_set()
            )

        finally:

            paralelo.cola_tareas.close()
            paralelo.cola_tareas.join_thread()

            paralelo.cola_resultados.close()
            paralelo.cola_resultados.join_thread()


if __name__ == "__main__":
    unittest.main()
