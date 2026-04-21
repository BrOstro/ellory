import asyncio
import json
from datetime import datetime, timedelta, UTC
from typing import Dict, Any, Optional
import aiohttp

class TechRadar:
    _cache: Dict[str, dict] = {}
    _cache_time: Dict[str, datetime] = {}

    COMMON_TECHS = {
        "next.js": {"repo": "vercel/next.js", "name": "Next.js"},
        "react": {"repo": "facebook/react", "name": "React"},
        "react-native": {"repo": "facebook/react-native", "name": "React Native"},
        "tailwindcss": {"repo": "tailwindlabs/tailwindcss", "name": "Tailwind CSS"},
        "vue": {"repo": "vuejs/core", "name": "Vue"},
        "nuxt": {"repo": "nuxt/nuxt", "name": "Nuxt"},
        "supabase": {"repo": "supabase/supabase", "name": "Supabase"},
        "firebase": {"name": "Firebase", "custom": True},
        "typescript": {"repo": "microsoft/TypeScript", "name": "TypeScript"},
    }

    @classmethod
    async def get_latest_landscape(cls) -> str:
        """Returns baseline tech landscape (cached for 7 days)"""
        key = "baseline_landscape"
        now = datetime.now(UTC)

        if key in cls._cache and now - cls._cache_time.get(key, datetime.min) < timedelta(days=7):
            return cls._cache[key]

        landscape = ["=== Current Tech Landscape (as of April 2026) ==="]

        async with aiohttp.ClientSession() as session:
            for tech_key, info in cls.COMMON_TECHS.items():
                try:
                    if info.get("custom"):
                        if tech_key == "firebase":
                            landscape.append("• Firebase: Latest JS SDK v12.x series - actively maintained")
                        continue

                    repo = info["repo"]
                    url = f"https://api.github.com/repos/{repo}/releases/latest"
                    async with session.get(url, timeout=10) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            version = data.get("tag_name", "unknown")
                            published = data.get("published_at", "")[:10]
                            landscape.append(f"• {info['name']}: {version} (released {published})")
                        else:
                            landscape.append(f"• {info['name']}: latest version unknown")
                except Exception as e:
                    landscape.append(f"• {info['name']}: fetch failed ({str(e)[:50]})")

        result = "\n".join(landscape)
        cls._cache[key] = result
        cls._cache_time[key] = now
        return result

    @classmethod
    async def get_tech_info(cls, tech_name: str) -> str:
        """On-demand lookup for any specific technology"""
        key = f"tech_{tech_name.lower()}"
        now = datetime.utcnow()

        if key in cls._cache and now - cls._cache_time.get(key, datetime.min) < timedelta(days=7):
            return cls._cache[key]

        # Simple GitHub search fallback
        async with aiohttp.ClientSession() as session:
            try:
                # Search for repo
                search_url = f"https://api.github.com/search/repositories?q={tech_name}+in:name&sort=stars"
                async with session.get(search_url, timeout=8) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if data["items"]:
                            repo = data["items"][0]
                            repo_full = repo["full_name"]
                            # Get latest release
                            release_url = f"https://api.github.com/repos/{repo_full}/releases/latest"
                            async with session.get(release_url) as r:
                                if r.status == 200:
                                    release = await r.json()
                                    version = release.get("tag_name", "unknown")
                                    return f"{tech_name}: Latest version {version} (repo: {repo_full})"
            except Exception:
                pass

        result = f"{tech_name}: Latest information could not be retrieved at this time."
        cls._cache[key] = result
        cls._cache_time[key] = now
        return result


tech_radar = TechRadar()