// SPDX-License-Identifier: Apache-2.0
// This file is part of Anabranch Core and is licensed under Apache-2.0 (see LICENSE and NOTICE).
import type { Router } from 'vitepress';

export const STORAGE_KEY_USER_LANG = 'cbnv_user_lang';

export function detectBrowserLanguage(): 'en' | 'zh' {
  if (typeof navigator === 'undefined') return 'zh';
  const choices = navigator.languages?.length ? navigator.languages : [navigator.language || ''];
  for (const value of choices) {
    const lang = value.toLowerCase();
    if (lang.startsWith('en')) return 'en';
    if (lang.startsWith('zh')) return 'zh';
  }
  return 'zh';
}

export function isEnglishPath(path: string): boolean {
  return path === '/en' || path.startsWith('/en/');
}

function localPath(path: string, base: string): { url: URL; relative: string; prefix: string } | null {
  const reference = typeof window === 'undefined' ? 'https://example.invalid/' : window.location.href;
  const origin = new URL(reference).origin;
  const normalized = '/' + base.replace(/^\/+|\/+$/g, '') + '/';
  const prefix = normalized === '//' ? '' : normalized.slice(0, -1);
  try {
    const url = new URL(path, reference);
    if (url.origin !== origin) return null;
    if (prefix && url.pathname !== prefix && !url.pathname.startsWith(prefix + '/')) return null;
    return { url, relative: url.pathname.slice(prefix.length) || '/', prefix };
  } catch { return null; }
}

function remember(language: 'en' | 'zh'): void {
  try { localStorage.setItem(STORAGE_KEY_USER_LANG, language); } catch {}
}

export function getTargetRedirectUrl(targetLang: 'en' | 'zh', currentPath: string, base = '/'): string | null {
  const local = localPath(currentPath, base);
  if (!local) return null;
  const currentIsEnglish = isEnglishPath(local.relative);
  if (currentIsEnglish === (targetLang === 'en')) return null;
  let target: string;
  if (targetLang === 'en') target = local.relative === '/' ? '/en/' : '/en' + local.relative;
  else target = local.relative === '/en' || local.relative === '/en/' ? '/' : local.relative.slice(3);
  const search = local.url.search || (typeof window !== 'undefined' ? window.location.search : '');
  const hash = local.url.hash || (typeof window !== 'undefined' ? window.location.hash : '');
  return local.prefix + target + search + hash;
}

/** Only the neutral project root uses a saved/browser preference. Deep URLs select their own language. */
export function checkAndApplyLanguageRedirect(base = '/'): boolean {
  if (typeof window === 'undefined') return false;
  const local = localPath(window.location.href, base);
  if (!local) return false;
  if (local.relative !== '/') {
    remember(isEnglishPath(local.relative) ? 'en' : 'zh');
    return false;
  }
  let selected = detectBrowserLanguage();
  try {
    const saved = localStorage.getItem(STORAGE_KEY_USER_LANG);
    if (saved === 'en' || saved === 'zh') selected = saved;
  } catch {}
  remember(selected);
  const destination = getTargetRedirectUrl(selected, window.location.href, base);
  if (!destination) return false;
  window.location.replace(destination);
  return true;
}

export function syncLanguageOnRoute(currentPath: string, base = '/'): void {
  if (typeof window === 'undefined') return;
  const local = localPath(currentPath, base);
  if (!local || local.relative === '/') return;
  remember(isEnglishPath(local.relative) ? 'en' : 'zh');
}

const listeningDocuments = new WeakSet<Document>();
export function setupLanguageSwitcherListener(base = '/'): void {
  if (typeof document === 'undefined' || listeningDocuments.has(document)) return;
  listeningDocuments.add(document);
  document.addEventListener('click', event => {
    const element = event.target;
    if (!(element instanceof Element)) return;
    const link = element.closest('a');
    if (!link) return;
    const marker = (link.getAttribute('hreflang') || link.getAttribute('lang') || '').toLowerCase();
    if (!link.closest('.VPNavBarTranslations, .VPNavScreenTranslations') && !/^(en|zh)(-|$)/.test(marker)) return;
    const href = (link.getAttribute('href') || '').trim();
    if (!href || href.startsWith('#')) return;
    const local = localPath(href, base);
    if (local) remember(isEnglishPath(local.relative) ? 'en' : 'zh');
  }, true);
}

const hookedRouters = new WeakSet<Router>();
/** Preserve a query only on an exact translated counterpart; keep VitePress navigation and prior hooks. */
export function setupLanguageRouteQuery(router: Router, base = '/'): void {
  if (typeof window === 'undefined' || hookedRouters.has(router)) return;
  hookedRouters.add(router);
  const previous = router.onBeforeRouteChange;
  router.onBeforeRouteChange = function (to: string) {
    const current = localPath(window.location.href, base);
    const target = localPath(to, base);
    if (current && target && current.url.search && !target.url.search) {
      const translated = getTargetRedirectUrl(isEnglishPath(current.relative) ? 'zh' : 'en', current.url.href, base);
      const counterpart = translated ? localPath(translated, base) : null;
      if (counterpart && target.url.pathname === counterpart.url.pathname) {
        target.url.search = current.url.search;
        return router.go(target.url.pathname + target.url.search + target.url.hash).then(() => false);
      }
    }
    return previous?.call(router, to);
  };
}
