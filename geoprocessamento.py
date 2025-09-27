from geopy.distance import geodesic
from typing import List, Dict, Tuple
import math

class GeoProcessamento:

    @staticmethod
    def calcular_distancia(coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        try:
            return geodesic(coord1, coord2).kilometers
        except Exception as e:
            raise Exception(f"Erro ao calcular distância: {e}")

    @staticmethod
    def calcular_distancia_haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        R = 6371.0

        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)

        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        a = (math.sin(dlat / 2)**2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c

    @staticmethod
    def filtrar_locais_por_proximidade(locais: List[Dict],
                                     ponto_referencia: Tuple[float, float],
                                     raio_km: float) -> List[Dict]:
        locais_proximos = []

        for local in locais:
            try:
                coord_local = (
                    local['coordenadas']['latitude'],
                    local['coordenadas']['longitude']
                )

                distancia = GeoProcessamento.calcular_distancia(ponto_referencia, coord_local)

                if distancia <= raio_km:
                    local_com_distancia = local.copy()
                    local_com_distancia['distancia_km'] = round(distancia, 2)
                    locais_proximos.append(local_com_distancia)

            except Exception as e:
                print(f"Erro ao processar local {local.get('nome_local', 'Unknown')}: {e}")
                continue

        locais_proximos.sort(key=lambda x: x['distancia_km'])
        return locais_proximos

    @staticmethod
    def encontrar_centro_geografico(locais: List[Dict]) -> Tuple[float, float]:
        if not locais:
            return (0.0, 0.0)

        total_lat = 0.0
        total_lon = 0.0
        count = 0

        for local in locais:
            try:
                total_lat += local['coordenadas']['latitude']
                total_lon += local['coordenadas']['longitude']
                count += 1
            except KeyError:
                continue

        if count == 0:
            return (0.0, 0.0)

        centro_lat = total_lat / count
        centro_lon = total_lon / count

        return (centro_lat, centro_lon)

    @staticmethod
    def calcular_area_cobertura(locais: List[Dict]) -> Dict:
        if not locais:
            return {
                'min_lat': 0, 'max_lat': 0,
                'min_lon': 0, 'max_lon': 0,
                'centro': (0, 0)
            }

        lats = []
        lons = []

        for local in locais:
            try:
                lats.append(local['coordenadas']['latitude'])
                lons.append(local['coordenadas']['longitude'])
            except KeyError:
                continue

        if not lats:
            return {
                'min_lat': 0, 'max_lat': 0,
                'min_lon': 0, 'max_lon': 0,
                'centro': (0, 0)
            }

        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)
        centro = ((min_lat + max_lat) / 2, (min_lon + max_lon) / 2)

        return {
            'min_lat': min_lat,
            'max_lat': max_lat,
            'min_lon': min_lon,
            'max_lon': max_lon,
            'centro': centro
        }

    @staticmethod
    def calcular_estatisticas_distancia(locais: List[Dict], ponto_referencia: Tuple[float, float]) -> Dict:
        if not locais:
            return {
                'min_distancia': 0,
                'max_distancia': 0,
                'distancia_media': 0,
                'distancia_mediana': 0,
                'total_locais': 0
            }

        distancias = []

        for local in locais:
            try:
                coord_local = (
                    local['coordenadas']['latitude'],
                    local['coordenadas']['longitude']
                )
                distancia = GeoProcessamento.calcular_distancia(ponto_referencia, coord_local)
                distancias.append(distancia)
            except:
                continue

        if not distancias:
            return {
                'min_distancia': 0,
                'max_distancia': 0,
                'distancia_media': 0,
                'distancia_mediana': 0,
                'total_locais': 0
            }

        distancias.sort()
        n = len(distancias)

        return {
            'min_distancia': round(min(distancias), 2),
            'max_distancia': round(max(distancias), 2),
            'distancia_media': round(sum(distancias) / n, 2),
            'distancia_mediana': round(distancias[n // 2] if n % 2 == 1
                                    else (distancias[n // 2 - 1] + distancias[n // 2]) / 2, 2),
            'total_locais': n
        }

    @staticmethod
    def gerar_pontos_circulo(centro: Tuple[float, float], raio_km: float, num_pontos: int = 8) -> List[Tuple[float, float]]:
        pontos = []
        lat_centro, lon_centro = centro

        delta_lat = raio_km / 111
        delta_lon = raio_km / (111 * math.cos(math.radians(lat_centro)))

        for i in range(num_pontos):
            angulo = 2 * math.pi * i / num_pontos
            lat = lat_centro + delta_lat * math.cos(angulo)
            lon = lon_centro + delta_lon * math.sin(angulo)
            pontos.append((lat, lon))

        return pontos

    @staticmethod
    def validar_coordenadas(latitude: float, longitude: float) -> bool:
        return (-90 <= latitude <= 90) and (-180 <= longitude <= 180)