import flet as ft
from UI.view import View
from model.model import Model


class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model
        self._soglia = None

    def handle_grafo(self, e):
        """Callback per il pulsante 'Crea Grafo'."""
        if getattr(self._model, "graph", None) is None:
            return

        try:
            anno = int(self._view.txt_anno.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per l'anno.")
            return
        if anno < 1950 or anno > 2024:
            self._view.show_alert("Anno fuori intervallo (1950-2024).")
            return

        self._model.build_weighted_graph(anno)
        self._view.lista_visualizzazione_1.controls.clear()
        self._view.lista_visualizzazione_1.controls.append(
            ft.Text(f"Grafo calcolato: {self._model.graph.number_of_nodes()} nodi, {self._model.graph.number_of_edges()} archi")
        )
        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.lista_visualizzazione_1.controls.append(ft.Text("Nessuna rotta fino all'anno indicato."))
        else:
            self._view.lista_visualizzazione_1.controls.append(ft.Text(f"Peso min: {min_p:.2f}, Peso max: {max_p:.2f}"))
        self._view.page.update()

    def handle_conta_archi(self, e):
        """Callback per il pulsante 'Conta Archi'."""
        if getattr(self._model, "graph", None) is None:
            return

        try:
            self._soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        min_p, max_p = self._model.get_edges_weight_min_max()
        if min_p is None:
            self._view.show_alert("Crea prima il grafo.")
            return
        if self._soglia < min_p or self._soglia > max_p:
            self._view.show_alert(f"Soglia fuori range ({min_p:.2f}-{max_p:.2f})")
            return

        minori, maggiori = self._model.count_edges_by_threshold(self._soglia)
        self._view.lista_visualizzazione_2.controls.clear()
        self._view.lista_visualizzazione_2.controls.append(ft.Text(f"Archi < {self._soglia}: {minori}, Archi > {self._soglia}: {maggiori}"))
        self._view.page.update()

    """Implementare la parte di ricerca del cammino minimo"""
    def handle_cammino_minimo(self, e):
        if getattr(self._model, "graph", None) is None:
            return

        try:
            self._soglia = float(self._view.txt_soglia.value)
        except ValueError:
            self._view.show_alert("Inserisci un numero valido per la soglia.")
            return

        cammino_minimo, peso_minimo = self._model.get_shortest_path_recursive(self._soglia)
        cammino_minimo_2, peso_minimo_2 = self._model.get_shortest_path_networkx(self._soglia)

        self._view.lista_visualizzazione_3.controls.clear()
        self._view.lista_visualizzazione_3.controls.append(ft.Text(f"Cammino minimo:"))

        if len(cammino_minimo) == 0:
            self._view.lista_visualizzazione_3.controls.append(
                ft.Text("Nessun cammino valido trovato.")
            )
        else:
            for i in range(len(cammino_minimo) - 1):
                nodo1 = cammino_minimo[i]
                nodo2 = cammino_minimo[i + 1]

                peso = self._model.graph[nodo1][nodo2]["weight"]

                self._view.lista_visualizzazione_3.controls.append(
                    ft.Text(f"[{nodo1.id}] {nodo1.name} -> [{nodo2.id}] {nodo2.name} [peso: {peso:.2f}]")
                )

        self._view.page.update()


