import httpx
from typing import List, Dict

class IBGEService:
    base_url = "https://servicodados.ibge.gov.br/api/v1/localidades"

    @classmethod
    async def get_estados(cls) -> List[Dict]:
        """
        Busca a lista de estados Brasileiros no IBGE, ordenando por nome.
        """
        # Recomendação futura: Inserir camada de Cache do Redis ou In-memory aqui.
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{cls.base_url}/estados?orderBy=nome")
            response.raise_for_status()
            return response.json()

    @classmethod
    async def get_municipios_por_estado(cls, uf: str) -> List[Dict]:
        """
        Busca a lista de municípios com base na sigla da Unidade Federativa (UF).
        Exemplo: 'CE'.
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{cls.base_url}/estados/{uf}/municipios?orderBy=nome")
            response.raise_for_status()
            return response.json()
