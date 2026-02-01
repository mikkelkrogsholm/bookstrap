#!/usr/bin/env python3
"""
Search Provider Abstraction Layer

Unified interface for multiple web search providers (Tavily, Brave, etc.)
"""

import os
import json
import requests
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from logger import get_logger

logger = get_logger(__name__)


class SearchProvider(ABC):
    """Abstract base class for search providers"""

    @abstractmethod
    def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Execute search and return results"""
        pass


class TavilySearch(SearchProvider):
    """Tavily AI search provider"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('TAVILY_API_KEY')
        self.base_url = 'https://api.tavily.com/search'

        if not self.api_key:
            raise ValueError("TAVILY_API_KEY not found in environment")

    def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search using Tavily API"""

        logger.info(f"Tavily search: {query}")

        payload = {
            'api_key': self.api_key,
            'query': query,
            'max_results': max_results,
            'search_depth': 'advanced',
            'include_answer': True,
            'include_raw_content': False
        }

        try:
            response = requests.post(self.base_url, json=payload, timeout=30)
            response.raise_for_status()

            data = response.json()
            results = []

            for item in data.get('results', []):
                results.append({
                    'title': item.get('title', ''),
                    'url': item.get('url', ''),
                    'snippet': item.get('content', ''),
                    'score': item.get('score', 0.0),
                    'provider': 'tavily'
                })

            logger.info(f"Tavily returned {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            return []


class BraveSearch(SearchProvider):
    """Brave Search API provider"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('BRAVE_API_KEY')
        self.base_url = 'https://api.search.brave.com/res/v1/web/search'

        if not self.api_key:
            raise ValueError("BRAVE_API_KEY not found in environment")

    def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search using Brave API"""

        logger.info(f"Brave search: {query}")

        headers = {
            'Accept': 'application/json',
            'X-Subscription-Token': self.api_key
        }

        params = {
            'q': query,
            'count': max_results
        }

        try:
            response = requests.get(
                self.base_url,
                headers=headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()
            results = []

            for item in data.get('web', {}).get('results', []):
                results.append({
                    'title': item.get('title', ''),
                    'url': item.get('url', ''),
                    'snippet': item.get('description', ''),
                    'score': 1.0,  # Brave doesn't provide relevance scores
                    'provider': 'brave'
                })

            logger.info(f"Brave returned {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Brave search failed: {e}")
            return []


class SerperSearch(SearchProvider):
    """Serper.dev Google Search API provider"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('SERPER_API_KEY')
        self.base_url = 'https://google.serper.dev/search'

        if not self.api_key:
            raise ValueError("SERPER_API_KEY not found in environment")

    def search(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search using Serper API"""

        logger.info(f"Serper search: {query}")

        headers = {
            'X-API-KEY': self.api_key,
            'Content-Type': 'application/json'
        }

        payload = {
            'q': query,
            'num': max_results
        }

        try:
            response = requests.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()
            results = []

            for item in data.get('organic', []):
                results.append({
                    'title': item.get('title', ''),
                    'url': item.get('link', ''),
                    'snippet': item.get('snippet', ''),
                    'score': item.get('position', 10) / 10.0,
                    'provider': 'serper'
                })

            logger.info(f"Serper returned {len(results)} results")
            return results

        except Exception as e:
            logger.error(f"Serper search failed: {e}")
            return []


class SearchManager:
    """Manage multiple search providers with fallback"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.providers = {}

        # Initialize configured providers
        provider_name = config.get('research', {}).get('provider', 'tavily')

        self._init_provider(provider_name)

    def _init_provider(self, provider_name: str):
        """Initialize a search provider"""

        try:
            if provider_name == 'tavily':
                self.providers['tavily'] = TavilySearch()
            elif provider_name == 'brave':
                self.providers['brave'] = BraveSearch()
            elif provider_name == 'serper':
                self.providers['serper'] = SerperSearch()
            else:
                logger.warning(f"Unknown provider: {provider_name}")

        except Exception as e:
            logger.error(f"Failed to initialize {provider_name}: {e}")

    def search(
        self,
        query: str,
        max_results: int = 10,
        provider: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search using configured provider with fallback.

        Args:
            query: Search query
            max_results: Maximum number of results
            provider: Specific provider to use (optional)

        Returns:
            List of search results
        """

        # Use specified provider or default
        provider_name = provider or self.config.get('research', {}).get('provider', 'tavily')

        # Try primary provider
        if provider_name in self.providers:
            results = self.providers[provider_name].search(query, max_results)
            if results:
                return results

        # Fallback to other providers
        for name, provider_obj in self.providers.items():
            if name != provider_name:
                logger.info(f"Falling back to {name}")
                results = provider_obj.search(query, max_results)
                if results:
                    return results

        logger.warning("All search providers failed")
        return []

    def add_provider(self, name: str, provider: SearchProvider):
        """Add a custom search provider"""

        self.providers[name] = provider
        logger.info(f"Added search provider: {name}")


def main():
    """CLI interface for search testing"""
    import argparse

    parser = argparse.ArgumentParser(description='Search Provider Test')
    parser.add_argument('query', help='Search query')
    parser.add_argument('--provider', choices=['tavily', 'brave', 'serper'],
                        default='tavily', help='Search provider')
    parser.add_argument('--max-results', type=int, default=10,
                        help='Maximum results')

    args = parser.parse_args()

    config = {
        'research': {
            'provider': args.provider
        }
    }

    manager = SearchManager(config)
    results = manager.search(args.query, args.max_results, args.provider)

    print(f"\nSearch: {args.query}")
    print(f"Provider: {args.provider}")
    print(f"Results: {len(results)}\n")

    for i, result in enumerate(results, 1):
        print(f"{i}. {result['title']}")
        print(f"   {result['url']}")
        print(f"   {result['snippet'][:150]}...")
        print()


if __name__ == '__main__':
    main()
