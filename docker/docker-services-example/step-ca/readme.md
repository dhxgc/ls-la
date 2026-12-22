# Центр сертификации

### Важные моменты:
1. После поднятия в логах будет запись, которая нужна для управлялки на клиенте, по типу:
```log
step-ca  | 2025/05/23 12:08:06 X.509 Root Fingerprint: 9a9c8189a92b5113935745d67c1ff3055d40cb97be3f7fec6e9ec79476817b04
```
2. Для управлялки есть автокомплит, нужно из `step_linux_amd64/autocomplete/bash_autocomplete` функцию и вызов скопировать в `/etc/bashrc` или `~/.bashrc`
3. При выдаче сертификата с SAN, если в CN указано доменное имя, а в SAN указан IP - то серт будет доверенным только для IP, а то что в CN - его ваще не ебет. Поэтому надо указывать доменное имя вторым параметром в SAN.

<br>

---

<br>

#### 1. Поднять:
> Не может создавать файлы, поэтому просто 777 на все тома
```bash
chmod 777 -R ./*
docker compose up -d
```

#### 2. Управлялка на клиента:
```bash
curl -fSL https://github.com/smallstep/cli/releases/latest/download/step_linux_amd64.tar.gz | tar -xzv
mv step_linux_amd64/bin/step /usr/local/bin
```

#### 2.1. Серт в доверенные:
```bash
cp ~/.step/certs/root_ca.crt /etc/pki/ca-trust/source/anchors/		# хз для какой системы может альт ссаный
cp root_ca.crt /usr/local/share/ca-certificates/ 					# debian13
update-ca-trust
```

#### 3. Подцепиться к серверу:
> HASH брать из пункта в начале
```bash
step ca bootstrap --ca-url https://<step-ca-ip>:9000 --fingerprint ___HASH___
```

#### 4.  Выпуск сертов:
> `provisioner` - из композа, вместо `example.local` - ___нужный CN___
```bash
# Минимальная команда для выдачи сертификта
step ca certificate \
  "example.local" \
  example.crt \ 
  example.key \
  --provisioner admin@example.com

# Дополнительные параметры
  --san "192.168.1.100" --san "some.dhxgc.local" # указать SAN (дополнительные имена, по которым будут обращаться)
  --not-after 2026-12-22T18:10:00Z				 # когда истекает сертификат (стоит учесть время, которое стоит на CA)
  --not-after 1h								 # когда истекает сертификат (через 1 час)
  
step ca certificate --not-after 1h --san "localhost" --san "test1crt" "192.168.1.38" test1.crt test1.key --provisioner admin@dhxgc.local
```

#### 5. Срок жизни сертификатов:
По умолчанию срок жизни 24 часа. Изменить его можно через `ca.json`. В блок `authority` добавил блок `claims`:
```json
	"authority": {
                "claims": {
                        "minTLSCertDuration": "5m",
                        "defaultTLSCertDuration": "87600h",
                        "maxTLSCertDuration": "87600h"
                },
                "provisioners": [
                        {
                                "type": "JWK",
                                "name": "admin@dhxgc.local",
                                "key": {
                                        "use": "sig",
                                        "kty": "EC",
                                        "kid": "ClGtzAFcYAJ2Qnl8lZcLIU_jqkxHYCQCJaPFX6ml2Bs",
                                        "crv": "P-256",
                                        "alg": "ES256",
                                        "x": "AW6onl8-1hpd4mdSL5qg7wTtDFu_aju2HyP7fZnLZHk",
                                        "y": "ceZW6ev0-1xTQ-TEelzc9V4K0eKOX7xNFTF0WjL4LUQ"
                                },
                                "encryptedKey": "eyJhbGciOiJQQkVTMi1IUzI1NitBMTI4S1ciLCJjdHkiOiJqd2sranNvbiIsImVuYyI6IkEyNTZHQ00iLCJwMmMiOjYwMDAwMCwicDJzIjoiZHM4V2cySFZ6bjVpUWwxb2NyQU80QSJ9.ss9BPDQHMD8HJw0gnPiZPU7ewqbGiWjxNHtzHLKCFLdrNASb8TYfGQ.7bdxiXzT6qlVHDmH.1Hl2fi-O00KPMLxLJkxvbQCjx_VL-URMZ5OIGIBHjw8HuK457EHN-FgpLpfe0I2UOpXBSP5afAvHpIGzu_9y0OEUmS5hmt5H3BXpM_LKQdqPn4_l7kkQbA4ucJWRbBqrOZd6u087wyydKCI2_CBvBSaW87_U0f5LRyZEazpoN9Zrk7L_E3Ml6VRacvJqkLHm7kjLS3cawcH_iDqS9McGdy-2E-348FGrpbNwlRiAusnF2-2edvwAQFpvnnUXAfvqujY4zYonGSKc-HFl6Ts6DZgz1qjp1Jnh0IizuM5GzxXhAid613OM9GCUBK0bXOm2DrK2kEB065Y2hc2mubI.F3sk0z_IWT4sTEiaWVRGPA"
                        }
                ]
        },
```