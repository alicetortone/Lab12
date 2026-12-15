import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.graph = nx.Graph()
        self._magazzini = []  #i nodi
        self._rotte = []   #gli archi
        self._diz_magazzini = {}

        self.best_path = []
        self.best_weight = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.graph.clear()
        self._diz_magazzini.clear()

        #salvo nella lista tutti i miei nodi (magazzini)
        self._magazzini = DAO.get_all_magazzini(year)

        #aggiungo i nodi al grafo
        for m in self._magazzini:
            self._diz_magazzini[m.id] = m
            self.graph.add_node(m)

        self._rotte = DAO.get_all_rotte(year)

        for r in self._rotte:
            if r.id_1 in self._diz_magazzini and r.id_2 in self._diz_magazzini:
                u = self._diz_magazzini[r.id_1]
                v =  self._diz_magazzini[r.id_2]
                peso = self._calcola_peso(r)
                self.graph.add_edge(u, v, weight = peso)

        return self.graph

    def _calcola_peso(self, rotta):
        peso=0
        if rotta.tipo == "autostrada":
            peso = float(rotta.distance) * 1
        if rotta.tipo == "statale":
            peso = float(rotta.distance) * 1.5
        if rotta.tipo == "sterrata":
            peso = float(rotta.distance) * 2

        return peso

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        pesi = []
        for (u,v) in self.graph.edges:
            peso = self.graph[u][v]["weight"]
            pesi.append(peso)

        if len(pesi) == 0:
            return None, None

        max_peso = max(pesi)
        min_peso = min(pesi)

        return min_peso, max_peso



    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for (u, v) in self.graph.edges:
            peso = self.graph[u][v]["weight"]
            if peso < float(soglia):
                minori += 1
            if peso > float(soglia):
                maggiori += 1
        #se è =, non lo conto

        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""

    def get_shortest_path_recursive(self, soglia):
        self.best_path = []
        self.best_weight = float("inf")

        for nodo in self.graph.nodes():
            self.ricorsione(nodo, [nodo], 0, soglia)

        return self.best_path, self.best_weight

    def ricorsione(self, nodo, path, peso_totale, soglia):
        if len(path) > 2:
            if peso_totale < self.best_weight:
                self.best_weight = peso_totale
                self.best_path = path.copy()

        if peso_totale >= self.best_weight:
            #concludo ricorsione tanto aggiungendo pesi sicuro non diminuisco il valore el peso totale (ho pesi positivi)
            return

        for vicino in self.graph.neighbors(nodo):
            peso = self.graph[nodo][vicino]["weight"]

            if peso > soglia and vicino not in path:
                path.append(vicino)
                peso_totale += peso
                self.ricorsione(vicino, path, peso_totale, soglia)
                path.pop()

        return self.best_path, self.best_weight

    def get_shortest_path_networkx(self, soglia):

        G = self.graph.copy()

        archi_da_rimuovere = []

        for u, v in G.edges():
            peso = G[u][v]["weight"]

            if peso <= soglia:
                archi_da_rimuovere.append((u, v))

        G.remove_edges_from(archi_da_rimuovere)

        best_path = []
        best_weight = float("inf")

        for nodo in G.nodes():

            vicini = list(G.neighbors(nodo))

            G2 = G.copy()
            G2.remove_node(nodo)

            for vicino in vicini:

                peso = G[nodo][vicino]["weight"]

                distanze, percorsi = nx.single_source_dijkstra(
                    G2, vicino, weight="weight"
                )

                for destinazione in distanze:

                    if destinazione != vicino:

                        peso_totale = peso + distanze[destinazione]

                        if peso_totale < best_weight:
                            best_weight = peso_totale
                            best_path = [nodo] + percorsi[destinazione]

        if len(best_path) == 0:
            return [], None

        return best_path, best_weight

