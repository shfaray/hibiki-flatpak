# hibiki для Flatpak

[![Статус: неофициально](https://img.shields.io/badge/status-unofficial-orange)](#дисклеймер)
[![Build Flatpak](https://github.com/shfaray/hibiki-flatpak/actions/workflows/build.yml/badge.svg)](https://github.com/shfaray/hibiki-flatpak/actions/workflows/build.yml)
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
| Версия | 4.0.1 |
| Архитектура | x86_64 |
| Runtime | `org.freedesktop.Platform` 26.08 |
| Base | `org.electronjs.Electron2.BaseApp` 26.08 |
| Ветка | `stable` |

## Установка

Нужен Flatpak. Сборка идёт через [Flatpak Builder](https://flathub.org/apps/org.flatpak.Builder) —
он сам подтянет SDK. Если в системе есть обычный `flatpak-builder`, см. вариант ниже.

```sh
git clone git@github.com:shfaray/hibiki-flatpak.git
cd hibiki-flatpak

flatpak install --user -y flathub org.flatpak.Builder \
    org.freedesktop.Sdk//26.08 \
    org.electronjs.Electron2.BaseApp//26.08

make install
```

`make install` скачивает AppImage (~172 МБ), распаковывает его внутри sandbox сборки и
устанавливает приложение в пользовательскую установку Flatpak.

Если `flatpak-builder` установлен обычным пакетом:

```sh
make BUILDER=flatpak-builder install
```

### Из готового bundle

```sh
make bundle
flatpak install --user ./io.github.akkirrai1337.Hibiki.flatpak
```

Bundle занимает около 133 МБ.

### Запуск

```sh
flatpak run io.github.akkirrai1337.Hibiki
```

Или через меню приложений — там hibiki появится под своим именем.

## Как устроено

- `io.github.akkirrai1337.Hibiki.yml` — манифест: runtime, права и источник AppImage.
- `hibiki.sh` — лаунчер. Выставляет `LD_LIBRARY_PATH` так же, как AppRun из AppImage, снимает
  переменную `APPIMAGE` (чтобы встроенный апдейтер не пытался заменить файл на хосте) и запускает
  приложение через `zypak-wrapper`, чтобы Chromium-песочница работала внутри Flatpak.
- `*.desktop`, `*.metainfo.xml`, `icons/` — интеграция с рабочим столом, иконки и схема
  `hibiki://` для Discord Rich Presence.
- `Makefile` — `build`, `install`, `run`, `bundle`, `lint`, `clean`.

Flatpak использует `org.electronjs.Electron2.BaseApp`: оттуда берутся zypak и библиотеки для
Electron. Сам Electron и файлы приложения распаковываются из официального AppImage.

## Данные и удаление

Данные приложения лежат в `~/.var/app/io.github.akkirrai1337.Hibiki/` (обычно
`config/hibiki-desktop`). Удаление Flatpak их не трогает:

```sh
flatpak uninstall io.github.akkirrai1337.Hibiki
rm -rf ~/.var/app/io.github.akkirrai1337.Hibiki
```

## Обновление

Встроенное обновление hibiki не может заменить файлы внутри `/app`, поэтому вместо установки
приложение откроет страницу релиза. Flatpak обновляется пересборкой:

1. Возьмите новый `hibiki-vX.Y.Z-linux-x64.AppImage` из
   [релизов](https://github.com/akkirrai1337/hibiki/releases).
2. Обновите в манифесте `url` и `sha256`, версию в `metainfo.xml` (блок `releases`) и, если
   менялся интерфейс, скриншоты.
3. Пересоберите: `make install`.

Блок `x-checker-data` совместим с `flatpak-external-data-checker`, если позже выкладывать
репозиторий на Flathub.

## Ограничения

- Только x86_64: upstream не публикует Linux-сборку для ARM.
- `--filesystem=home` добавлен, чтобы сохранение резервной копии и экспорт логов работали с любой
  папкой в домашнем каталоге. Если это слишком широко, уберите строку из `finish-args` или
  ограничьте доступ через Flatseal.
- Встроенный апдейтер не применяет обновления внутри Flatpak — только открывает страницу релиза.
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
