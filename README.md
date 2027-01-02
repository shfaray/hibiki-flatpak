# hibiki для Flatpak

[![Статус: неофициально](https://img.shields.io/badge/status-unofficial-orange)](#дисклеймер)
[![Publish Flatpak repo](https://github.com/shfaray/hibiki-flatpak/actions/workflows/publish.yml/badge.svg)](https://github.com/shfaray/hibiki-flatpak/actions/workflows/publish.yml)
[![Лицензия: GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue)](LICENSE)
[![Платформа: Linux x86_64](https://img.shields.io/badge/platform-Linux%20x86__64-lightgrey)](#ограничения)

> [!WARNING]
> **Это неофициальная сборка.** Репозиторий не связан с автором hibiki
> ([akkirrai1337](https://github.com/akkirrai1337)), не одобрен им и не поддерживается.
> Ошибки самого приложения репортите в [upstream](https://github.com/akkirrai1337/hibiki/issues),
> проблемы упаковки — в [issues этого репозитория](https://github.com/shfaray/hibiki-flatpak/issues).

Неофициальный Flatpak для [hibiki](https://github.com/akkirrai1337/hibiki) — аниме-клиента на
Electron с подключаемыми Aniyomi-источниками, встроенным плеером и офлайн-загрузками.

Пакет собирается из официального Linux-релиза (AppImage), поэтому сохраняются вкомпилированные
client ID для AniList, MyAnimeList и Shikimori. Сборка из исходников без секретов автора их не
получит.

![Главный экран hibiki](https://raw.githubusercontent.com/akkirrai1337/hibiki/main/docs/screenshots/desktop-home.jpg)

| | |
|---|---|
| App ID | `io.github.akkirrai1337.Hibiki` |
| Версия | 4.1.0 |
| Архитектура | x86_64 |
| Runtime | `org.freedesktop.Platform` 26.08 |
| Base | `org.electronjs.Electron2.BaseApp` 26.08 |
| Ветка | `stable` |
| Репозиторий | https://shfaray.github.io/hibiki-flatpak/ |

## Подключить репозиторий

```sh
flatpak remote-add --if-not-exists hibiki \
    https://shfaray.github.io/hibiki-flatpak/hibiki.flatpakrepo

flatpak install hibiki io.github.akkirrai1337.Hibiki
```

Обновления приходят обычным `flatpak update`:

```sh
flatpak update
```

Удаление:

```sh
flatpak uninstall io.github.akkirrai1337.Hibiki
flatpak remote-delete hibiki
```

Репозиторий собирается и публикуется на GitHub Pages из этого репозитория. Workflow
[`Check upstream release`](.github/workflows/check-upstream.yml) каждые два часа проверяет релизы
upstream и при новой версии запускает сборку. Workflow
[`Publish Flatpak repo`](.github/workflows/publish.yml):

- пересобирает и публикует репозиторий при каждом пуше в `main`;
- по запуску от проверки upstream обновляет манифест и публикует новую версию;
- может быть запущен вручную через Actions.

Репозиторий не подписан GPG: Flatpak отключает проверку подписи для этого remote. Обновления идут
по HTTPS, но доверие держится на защите GitHub-аккаунта. Если нужна GPG-подпись, её можно добавить
отдельно.

## Сборка из исходников

Нужен Flatpak. Сборка идёт через [Flatpak Builder](https://flathub.org/apps/org.flatpak.Builder) —
он сам подтянет SDK. Если в системе есть обычный `flatpak-builder`, см. вариант ниже.

```sh
git clone https://github.com/shfaray/hibiki-flatpak.git
cd hibiki-flatpak

flatpak install --user -y flathub org.flatpak.Builder \
    org.freedesktop.Sdk//26.08 \
    org.electronjs.Electron2.BaseApp//26.08

make install
```

`make install` скачивает AppImage (~172 МБ), распаковывает его внутри sandbox сборки и
устанавливает приложение из локального репозитория в пользовательскую установку Flatpak.

Если `flatpak-builder` установлен обычным пакетом:

```sh
make BUILDER=flatpak-builder install
```

### Готовый bundle

```sh
make bundle
flatpak install --user ./io.github.akkirrai1337.Hibiki.flatpak
```

Bundle занимает около 133 МБ. Его удобно передать на машину без доступа к Pages.

## Как устроено

- `io.github.akkirrai1337.Hibiki.yml` — манифест: runtime, права и источник AppImage.
- `hibiki.sh` — лаунчер. Выставляет `LD_LIBRARY_PATH` как AppRun из AppImage, снимает переменную
  `APPIMAGE` (чтобы встроенный апдейтер не пытался заменить файл на хосте) и запускает приложение
  через `zypak-wrapper`, чтобы Chromium-песочница работала внутри Flatpak.
- `*.desktop`, `*.metainfo.xml`, `icons/` — интеграция с рабочим столом, иконки и схема
  `hibiki://` для Discord Rich Presence.
- `hibiki.flatpakrepo` — файл для `flatpak remote-add`.
- `static/index.html` — страница репозитория на GitHub Pages.
- `scripts/check_upstream.py` — обновляет манифест по `update-manifest.json` из последнего релиза.
- `Makefile` — `build`, `update-repo`, `pages`, `install`, `bundle`, `lint`, `clean`.

Flatpak использует `org.electronjs.Electron2.BaseApp`: оттуда берутся zypak и библиотеки для
Electron. Сам Electron и файлы приложения распаковываются из официального AppImage.

## Локальная проверка репозитория

```sh
make pages
python3 -m http.server -d public 8000
```

После этого можно добавить тестовый remote:

```sh
flatpak remote-add --user --if-not-exists --no-gpg-verify hibiki-local \
    http://127.0.0.1:8000/repo/
```

## Данные и удаление

Данные приложения лежат в `~/.var/app/io.github.akkirrai1337.Hibiki/` (обычно
`config/hibiki-desktop`). Удаление Flatpak их не трогает:

```sh
flatpak uninstall io.github.akkirrai1337.Hibiki
rm -rf ~/.var/app/io.github.akkirrai1337.Hibiki
```

## Обновление версии

В обычном режиме обновлением занимается CI. Вручную:

1. Возьмите новый `hibiki-vX.Y.Z-linux-x64.AppImage` из
   [релизов](https://github.com/akkirrai1337/hibiki/releases).
2. Обновите в манифесте `url` и `sha256`, версию в `metainfo.xml` (блок `releases`) и таблицу в
   README.
3. Пересоберите и опубликуйте: `make pages`, затем пуш в `main`.

`python3 scripts/check_upstream.py` делает шаги 1–2 автоматически по
`update-manifest.json` из последнего релиза. Его запускает workflow проверки upstream — каждые два
часа, а при новой версии он же стартует сборку.

## Ограничения

- Только x86_64: upstream не публикует Linux-сборку для ARM.
- `--filesystem=home` добавлен, чтобы сохранение резервной копии и экспорт логов работали с любой
  папкой в домашнем каталоге. Если это слишком широко, уберите строку из `finish-args` или
  ограничьте доступ через Flatseal.
- Встроенный апдейтер hibiki не применяет обновления внутри Flatpak — обновляйтесь через
  `flatpak update`.
- Репозиторий не подписан GPG. Для домашнего репозитория на GitHub Pages это обычный компромисс,
  но не для публичного распространения на много пользователей.
- Пакет не связан с автором hibiki и не является официальным каналом распространения.

## Проверки

```sh
make lint
```

Запускает `flatpak-builder-lint` для манифеста и AppStream и проверяет метаданные.

## Лицензия

Код упаковки в этом репозитории распространяется по [GPL-3.0-only](LICENSE), как и само
приложение. Иконки и скриншоты принадлежат автору hibiki. Само приложение разрабатывается
[akkirrai1337](https://github.com/akkirrai1337) и не является частью этого репозитория.
