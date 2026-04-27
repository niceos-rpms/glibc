#!/bin/sh
# Скрипт для генерации локалей в UNIX-подобных системах
# Разработчик: ООО "НАЙС СОФТ ГРУПП"
# ИНН: 5024245440
# Email: niceos@ncsgp.ru
# Лицензия: ООО "НАЙС СОФТ ГРУПП" — все права защищены

set -e  # Останавливать выполнение при любой ошибке

# Определение путей к конфигурационному файлу и директории локалей
LOCALEGEN=/etc/locale-gen.conf  # Файл конфигурации локалей
LOCALES=/usr/share/i18n/locales  # Директория с шаблонами локалей

# Отключение POSIXLY_CORRECT, если установлено, для корректной работы
if [ -n "$POSIXLY_CORRECT" ]; then
  unset POSIXLY_CORRECT
fi

# Проверка существования и непустоты файла конфигурации, иначе выход
[ -f "$LOCALEGEN" -a -s "$LOCALEGEN" ] || { echo "Конфигурационный файл $LOCALEGEN отсутствует или пуст"; exit 0; }

# Удаление старых данных локалей перед генерацией новых
echo "Очистка старых локалей..."
rm -rf /usr/lib/locale/* 2>/dev/null || true  # Игнорируем ошибки удаления

# Установка прав доступа для создаваемых файлов
umask 022

# Функция проверки корректности записи (локаль и кодировка)
is_entry_ok() {
  if [ -n "$locale" ] && [ -n "$charset" ]; then
    return 0  # Успех
  else
    echo "Ошибка: Некорректная запись '$locale $charset'"
    return 1  # Ошибка
  fi
}

echo "Генерация локалей началась..."

# Построчное чтение файла конфигурации
while read -r locale charset; do
  # Пропуск комментариев (строки начинаются с #) и пустых строк
  case "$locale" in
    \#*|"") continue ;;
  esac

  # Проверка корректности записи
  is_entry_ok || continue

  # Форматированный вывод текущей локали
  printf "  %s" "$(echo "$locale" | sed 's/\([^.\@]*\).*/\1/')"  # Основная часть локали
  printf ".%s" "$charset"  # Кодировка
  printf "%s" "$(echo "$locale" | sed 's/\([^\@]*\)\(\@.*\)*/\2/')"  # Модификатор (если есть)
  printf "... "

  # Определение входного файла для localedef
  if [ -f "$LOCALES/$locale" ]; then
    input="$locale"
  else
    input=$(echo "$locale" | sed 's/\([^.]*\)[^@]*\(.*\)/\1\2/')
  fi

  # Генерация локали с помощью localedef
  localedef -i "$input" -c -f "$charset" -A /usr/share/locale/locale.alias "$locale" 2>/dev/null
  echo "готово"
done < "$LOCALEGEN"

echo "Генерация локалей завершена."
