# Sweetie Pack

Сборка SweetieFox_UwU для Minecraft 1.20.1, Forge 47.4.10, Java 17. [Оригинал на CurseForge](https://www.curseforge.com/minecraft/modpacks/sweetiepack/files/8729117). В экспорте Sweetie Pack.zip пустые поля версии и автора. Метка cf-8729117 обозначает файл CurseForge, название в библиотеке и на диске — Sweetie Pack.

Раздел «Классика и альтернативные режимы», ID minecraft-26. Для игры автор рекомендует 8 ГиБ. В поставке все 96 авторских JAR, 273 файла конфигурации, семь шейдеров и шесть ресурспаков. Автор выбрал Complementary Unbound. Личные ZIP можно добавлять в папки shaderpacks и resourcepacks в Packs/Sweetie Pack.

## Управление

Предлагаемая раскладка оставляет B для рюкзака, J для новой метки, M для карты, H для вызова лошади и Shift+H для её выбора. F6 перезагружает шейдеры. Снимок 145 назначений Forge и проверка сочетаний находятся в tools/qa. Сохранены контекстные клавиши JEI, управление транспортом и подсказка Jade при приседании.

## Повторная подготовка

Из корня LANMinecraft задайте $s как путь к этому репозиторию и $d как новую папку внутри artifacts/agent-runs с RUN.json. Установите Python 3.12. Клиентский экспорт можно передать через --client-archive.

~~~powershell
$c = 'tools/PackData/CurseForge'
python -B "$c/release_overlay.py" stage --locked --pack-source "$s" --output "$d/stage"
python -B "$s/tools/release.py" --stage "$d/stage" --verify-only
python -B "$s/tools/release.py" --stage "$d/stage" --output "$d/release"
python -B "$c/release_overlay.py" verify --pack-source "$s" --stage "$d/stage" --manifest "$d/release/pack-manifest.json"
~~~

При обновлении сохраните upstream-client-lock и upstream-lock для сравнения. Снимите новый экспорт через prepare.py --client-only, выполните release_overlay.py review-update. Сверьте точный состав, условия распространения, назначения ZIP, ссылки и входы слоя. Указанные в tools/overlay.json настройки и агент обязательны. Файл launcher/options-default.txt задаёт только значение по умолчанию, личные настройки не входят в pack-owned. При смене платформы проверьте байткод установленного Forge и обе ветви сравнения Lifecycle. Инструкции по сборке агента в tools/experimental-warnings. Пересмотрите квитанцию, distribution-lock и снимок ModList после проверки клиента. Запускайте tools/build_loaded_inventory.py с папкой stage, native-mods.tsv и путём library/loaded-mods.json. Проверяйте раскладку через tools/qa/controls.py. Не принимайте новые хеши автоматически.

## Происхождение

Права на авторскую сборку сохраняет SweetieFox_UwU (All Rights Reserved). Размещение полного состава через GitHub Releases согласовано владельцем проекта. Отдельные компоненты принадлежат своим авторам. Имена, страницы проектов, номера файлов и SHA256 перечислены в [реестре](tools/author-pages.json). Лицензии внутри JAR и ZIP сохранены. Источник баннера указан в library/preview-source.json. Rubidium здесь является идентификатором совместимости Embeddium. Лицензия ASM находится в [LICENSE.asm.txt](tools/experimental-warnings/LICENSE.asm.txt).
