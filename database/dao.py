from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    def get_all_magazzini(anno: int):

        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT DISTINCT  m.id,  m.nome
                FROM magazzino m , rotta r
                WHERE (m.id = r.id_magazzino1 OR m.id = r.id_magazzino2) AND r.anno <= %s
                """
        cursor.execute(query, (anno,))
        for row in cursor:
            magazzino = Magazzino(row['id'], row['nome'])
            result.append(magazzino)
        cursor.close()
        conn.close()
        return result

    def get_all_rotte(anno: int):
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """SELECT id_magazzino1 , id_magazzino2 , tipo_strada , distanza 
                    FROM rotta 
                    WHERE anno <= %s"""

        cursor.execute(query, (anno,))

        for row in cursor:
            rotta = Rotta(row['id_magazzino1'], row['id_magazzino2'], row['distanza'], row['tipo_strada'])
            result.append(rotta)
        cursor.close()
        conn.close()
        return result