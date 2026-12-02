"""Datos del juego.

Este es el ÚNICO lugar donde se definen los personajes, las armas, los mapas
y las dificultades. Si agregas o quitas elementos aquí, la aplicación genera
automáticamente las nuevas combinaciones al volver a abrirla.

Las combinaciones son el producto cartesiano de las cuatro listas:
personajes × armas × mapas × dificultades.
"""

NOMBRE_JUEGO = "20 Minutes Till Dawn"

PERSONAJES = [
    "Shana",
    "Diamond",
    "Scarlett",
    "Hina",
    "Spark",
    "Lilith",
    "Abby",
    "Yuki",
    "Luna",
    "Dasher",
    "Katana",
    "Hastur",
    "Raven",
]

ARMAS = [
    "Revolver",
    "Escopeta",
    "Ballesta",
    "Cañon de llamas",
    "SMG Doble",
    "Batgun",
    "Lanzagranadas",
    "Arco mágico",
    "Espada ciclón",
    "Cuchillo salvo",
    "Pistola de riego",
]

MAPAS = [
    "Bosque",
    "Templo",
    "Huerto de calabazas",
]

# Dificultades de 0 a 15, ambas incluidas.
DIFICULTADES = list(range(16))
