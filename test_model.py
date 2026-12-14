from model.model import Model
model = Model()
graf = model.build_weighted_graph(1956)
print(graf.edges)
