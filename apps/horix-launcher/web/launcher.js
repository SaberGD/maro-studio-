'use strict';

const apps = [...document.querySelectorAll('[data-app]')];
const language = document.querySelector('#language');
const search = document.querySelector('#search');
const label = document.querySelector('label[for="search"]');
const sort = document.querySelector('#sort');
const translations = [...document.querySelectorAll('[data-en]')]
  .map(element => [element, element.textContent, element.dataset.en]);

function filterApps() {
  const term = search.value.trim().toLocaleLowerCase();
  for (const app of apps) {
    app.hidden = !app.textContent.toLocaleLowerCase().includes(term);
  }
  document.querySelector('#empty').hidden = apps.some(app => !app.hidden);
}

function setLanguage(lang) {
  document.documentElement.lang = lang;
  const guide = document.querySelector('#connect-guide');
  if (guide) guide.search = lang === 'en' ? '?lang=en' : '';
  document.documentElement.dir = lang === 'en' ? 'ltr' : 'rtl';
  language.lang = lang === 'en' ? 'ar' : 'en';
  language.textContent = lang === 'en' ? 'العربية' : 'English';
  for (const [element, ar, en] of translations) {
    element.textContent = lang === 'en' ? en : ar;
  }
  sort.setAttribute('aria-label', lang === 'en' ? 'Sort apps' : 'ترتيب البرامج');
  filterApps();
}

language.addEventListener('click', () => {
  setLanguage(document.documentElement.lang === 'ar' ? 'en' : 'ar');
});
search.addEventListener('input', filterApps);
sort.addEventListener('change', () => {
  const ordered = sort.value === 'name'
    ? [...apps].sort((a, b) => a.querySelector('h3').textContent.localeCompare(b.querySelector('h3').textContent))
    : apps;
  document.querySelector('.catalog').append(...ordered);
});
for (const details of document.querySelectorAll('.app-details')) {
  details.addEventListener('toggle', () => {
    const img = details.querySelector('[data-preview]');
    if (details.open && img.hidden) {
      img.src = img.dataset.preview;
      img.hidden = false;
    }
  });
}
language.hidden = label.hidden = search.hidden = sort.hidden = false;
setLanguage('ar');

function releaseAsset(release, suffix) {
  const asset = release?.assets?.find(item => item.name.endsWith(suffix));
  if (!asset) return null;
  const url = new URL(asset.download_url);
  const prefix = '/SaberGD/maro-studio-/releases/download/';
  return url.origin === 'https://github.com' && url.pathname.startsWith(prefix) ? url.href : null;
}

fetch('release_info.json', { cache: 'no-cache' })
  .then(response => {
    if (!response.ok) throw new Error('Release feed unavailable');
    return response.json();
  })
  .then(data => {
    const releases = data.release_info.apps;
    const launcher = releases['horix-launcher']?.latest_release;
    const installer = releaseAsset(launcher, '-windows-x64-setup.exe') || releaseAsset(launcher, '-windows-x64-portable.zip');
    if (installer) {
      document.querySelector('#launcher-download').href = installer;
      document.querySelector('#launcher-version').textContent = 'Windows 10 / 11 · x64 · v' + launcher.version;
    }
    for (const app of apps) {
      const release = releases[app.dataset.app]?.latest_release;
      if (!release) continue;
      app.querySelector('[data-version]').textContent = 'v' + release.version;
      const windows = releaseAsset(release, '-windows-x64-portable.zip');
      if (windows) {
        const link = app.querySelector('[data-windows]');
        link.href = windows;
        link.hidden = false;
      }
    }
    filterApps();
  })
  .catch(() => {
    document.querySelector('#offline').hidden = false;
  });
