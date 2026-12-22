## `zabbix`

#### Преднастройка TLS:

> Источник: [Документация](https://www.zabbix.com/documentation/current/en/manual/security/using_certificates)

> В документации zabbix сказано, что оно хуево работает с сертификатами, имеющими расширение X.509v3 (aka с флагами SAN): :При использовании сертификатов X.509 v3 в Zabbix некоторые расширения могут не поддерживаться в полной мере или приводить к непоследовательному поведению."

1. Подготовить серты (смотрим `docker/step-ca`), добавить корневой CA-серт в доверенные
2. Скопировать серты в домашнюю папку zabbix:
```bash
lslogins zabbix						# посмотреть где папка zabbix'a

cp root_ca.crt zabbix-server.* /var/lib/zabbix/
chown zabbix:zabbix /var/lib/zabbix/root_ca.crt /var/lib/zabbix/zabbix-server.*
chmod 700 /var/lib/zabbix/root_ca.crt /var/lib/zabbix/zabbix-server.*
```
3. Меняем конфигу сервера, перезагружаем:
```conf
TLSCAFile=/var/lib/zabbix/root_ca.crt
TLSCertFile=/var/lib/zabbix/zabbix-server.crt
TLSKeyFile=/var/lib/zabbix/zabbix-server.key
```
4. На клиенте, перед тем как добавить это все в вебчике, надо изменить следующие параметры:
```conf
TLSConnect=cert
TLSAccept=cert
TLSCAFile=/var/lib/zabbix/root_ca.crt
TLSCertFile=/var/lib/zabbix/test-agent.crt
TLSKeyFile=/var/lib/zabbix/test-agent.key
```

#### Настройка сертификатов для веб-интерфейса (Apache2)
1. Проверить поддержку SSL, серты сгенерить и закинуть именно туда:
```bash
a2enmod ssl
mv zabbix-web.crt /etc/ssl/certs/
mv zabbix-web.key /etc/ssl/private/
```
2. Добавить в `/etc/apache2/sites-enabled/000-default.conf`:
```xml
VirtualHost *:443>
        ServerName zabbix.dhxgc.local
        SSLEngine on
        SSLCertificateFile /etc/ssl/certs/zabbix-web.crt
        SSLCertificateKeyFile /etc/ssl/private/zabbix-web.key
        DocumentRoot /usr/share/zabbix

        <Directory "/usr/share/zabbix">
                Options FollowSymLinks
                AllowOverride None
                Require all granted
        </Directory>
</VirtualHost>
```
3. Опционально: убрать дефолтную страницу (и ебучую страницу с ошибкой об обновлении (КАКОГО ХУЯ ВООБЩЕ??)):
```xml
# добавить перед всеми в /etc/apache2/conf-enabled/zabbix.conf:
<Directory "/">
    Order deny,allow
    Deny from all
</Directory>
```
4. Опционально: включить редирект с HTTP на HTTPS:
```bash
a2enmod rewrite && systemctl restart apache2
```
```xml
# В дефолтном виртуальном хосте *:80 /etc/apache2/sites-enabled/000-default.conf добавить эти строки:
		RewriteEngine on
        RewriteCond %{HTTPS} off [OR]
        RewriteCond %{HTTP:X-Forwarded-Proto} !https
        RewriteRule ^/(.*) https://%{HTTP_HOST}/$1 [NC,R=301,L]
```

---

#### Действия в веб-интерфейсе:

1. Сменить пароль:
User settings - Profile - Change password

2. Добавить пользователя
Users - Users - Create user - username|name|lastname|password -> Permissions -> Role

3. Добавить хост:
3.1. Обычный:
Data collections - Hosts - Create host:
							 - Host name
							 - Template
							 - Host groups
							 - Interfaces - Add - IP|Port
3.2. Добавить шифрование:
см. п.3.1. (там же есть пункт `Encryption`:
							 - Connection to host: Certificate
							 - Connection from host: Certificate
---

#### Минимально необходимая настройка на клиенте:

1. Установить:
```bash
wget https://repo.zabbix.com/zabbix/7.4/release/debian/pool/main/z/zabbix-release/zabbix-release_latest_7.4+debian13_all.deb
dpkg -i zabbix-release_latest_7.4+debian13_all.deb
apt update

apt install zabbix-agent

systemctl restart zabbix-agent
systemctl enable zabbix-agent
```

2. Отредачить `zabbix-agentd.conf`:
```ini
PidFile=/run/zabbix/zabbix_agentd.pid
LogFile=/var/log/zabbix/zabbix_agentd.log
LogFileSize=0
Server=192.168.1.59
ServerActive=192.168.1.59
Hostname=zabbix-test-agent
Include=/etc/zabbix/zabbix_agentd.d/*.conf
```