# Демонстрация автотестов StoreForHome

Откройте PowerShell в корне проекта. Для основного набора нужны установленный Chromium и заполненный локальный `.env` по образцу `.env.example`. Команды первичной установки приведены в [README.md](README.md).

## 2. Запуск с видимым Chromium

```powershell
New-Item -ItemType Directory -Force .cache | Out-Null
.\.venv\Scripts\python.exe -m pytest --browser chromium --headed --slowmo 150 -o log_cli=true --log-cli-level=INFO --log-file=.cache/defense-run.log --log-file-level=INFO --alluredir=allure-results --clean-alluredir
```

`--headed` открывает окно браузера. `--slowmo 150` добавляет небольшую задержку между действиями Playwright, чтобы их было видно. Команда запускает весь набор из 14 тестов. Для короткого показа добавьте `-m cart`, чтобы показать добавление товара и пересчёт количества, или `-m e2e`, чтобы показать авторизацию и оформление до кнопки «Подтвердить заказ».

## 3. Логи и скрытие учётных данных

Во время прогона шаги видны в терминале. Сохранённый лог открывается командой:

```powershell
Get-Content -Encoding UTF8 .cache\defense-run.log
```

Покажите заголовки шагов, например «Войти через форму покупателя». В логе выводятся названия действий, а значения логина и пароля исключаются. При ошибке заполнения поля `BaseElement.fill_private()` заменяет сообщение Playwright на «Не удалось заполнить поле формы». На снимках Allure поля закрашиваются функцией `attach_failure()`. [ui/base.py](ui/base.py) · [core/reporting.py](core/reporting.py)

Для отдельной демонстрации запускайте следующую команду. Сценарий открывает локально сымитированную форму в Chromium, вводит вымышленные данные и намеренно вызывает одну ошибку. Результат `1 failed` ожидаем. Демонстрация запускается явным указанием файла и хранит результаты отдельно от 14 основных тестов.

```powershell
New-Item -ItemType Directory -Force .cache | Out-Null
.\.venv\Scripts\python.exe -m pytest demo/reporting_demo.py --browser chromium --headed -o log_cli=true --log-cli-level=INFO --log-file=.cache/diagnostic-demo.log --log-file-level=INFO --alluredir=.cache/diagnostic-results --clean-alluredir
```

Покажите короткое сообщение об ошибке в выводе pytest. Затем откройте журнал шагов и проверьте, что оба вымышленных значения отсутствуют в текстовых результатах.

```powershell
Get-Content -Encoding UTF8 .cache\diagnostic-demo.log
$files = @(Get-Item .cache\diagnostic-demo.log) + @(Get-ChildItem .cache\diagnostic-results -File | Where-Object Extension -in '.json', '.txt')
$foundCount = @($files | Select-String -SimpleMatch -Pattern 'defense-demo@example.invalid', 'DEMO-ONLY-9f4c73').Count
if ($foundCount -gt 0) { throw 'Демонстрационные значения найдены в тексте' }
'Демонстрационные значения отсутствуют в логе и текстовых результатах Allure'
```

## 4. Ссылка для отправки преподавателю

Ко времени практики отправьте преподавателю ссылку на корень публичного репозитория. В нём доступны исходники, команды запуска, описание архитектуры и шаблон `.env.example`. [Репозиторий на GitHub](https://github.com/Innity67/storeforhome-ui-tests)

## 5. Отчёт Allure и вложенный скриншот

После запуска основного набора соберите и откройте его отчёт.

```powershell
npx.cmd --yes --package=allure@3.33.0 allure awesome allure-results --single-file --lang ru --output allure-report
Start-Process .\allure-report\index.html
```

Для показа скриншота соберите отдельный отчёт после контролируемой ошибки из шага 3.

```powershell
npx.cmd --yes --package=allure@3.33.0 allure awesome .cache/diagnostic-results --single-file --lang ru --output .cache/diagnostic-report
Start-Process .\.cache\diagnostic-report\index.html
```

В отчёте откройте упавший тест `test_masked_login_failure`. Во вложениях найдите **«Место сбоя»** и раскройте PNG. На снимке поля email и пароля закрыты цветными прямоугольниками. Точка вызова снимка при падении находится в хуке `pytest_runtest_makereport`, а выбор области и маскирование выполняет `attach_failure()`. [conftest.py](conftest.py) · [core/reporting.py](core/reporting.py)

## 6. Описание страницы и локаторы

Для показа откройте `LoginPage` в IDE и пролистайте до свойства `form` и метода `submit()`. Свойство находит форму входа, а метод ищет внутри неё поля `#email`, `#password` и кнопку `button[type="submit"]`. В `test_auth.py` можно показать, как сценарий вызывает эту страницу. [ui/account.py](ui/account.py#L8-L20) · [autotest/test_auth.py](autotest/test_auth.py)

| Объект страницы | Примеры локаторов | Где открыть |
| --- | --- | --- |
| `LoginPage` | `form[action="/client_account/session"]`, `#email`, `#password` | [ui/account.py](ui/account.py#L8) |
| `AccountPage` | `input[name="client[email]"]:visible` | [ui/account.py](ui/account.py#L41) |
| `CatalogPage` | `form[action="/search"] input[name="q"]:visible` | [ui/shop.py](ui/shop.py#L47) |
| `ProductPage` | `h1.product-title`, `[data-item-add]:visible` | [ui/shop.py](ui/shop.py#L63) |
| `CartPage` | `#insales-section-cart`, `.cart-item`, `[data-quantity-change="1"]` | [ui/shop.py](ui/shop.py#L79) |
| `CheckoutPage` | `#insales-section-checkout`, `#total_price`, `#create_order` | [ui/checkout.py](ui/checkout.py#L8) |

Подробное объяснение страниц и методов находится в разделе «Пакет ui». [ARCHITECTURE.md](ARCHITECTURE.md)
