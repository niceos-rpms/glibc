%bcond_with     32bit

%global security_hardening nonow
%global glibc_target_cpu %{_build}
%global __brp_elfperms /bin/true
%global _ima_sign_command %{nil}

Name:           glibc
Version:        2.42
Release:        3%{?dist}
Summary:        The GNU C Library
Summary(ru):    Основная библиотека GNU C
License:        LGPLv2+ and LGPLv2+ with exceptions and GPLv2+ and GPLv2+ with exceptions and BSD and Inner-Net and ISC and Public Domain and GFDL
URL:            https://www.gnu.org/software/libc/
Source0:        https://ftp.gnu.org/gnu/glibc/glibc-%{version}.tar.xz
Source1:        locale-gen.sh
Source2:        locale-gen.conf
Source3:        macros.ldconfig
Patch0:         glibc-2.41-fhs-1.patch
# NiceOS glibc stable security backports BEGIN
# CVE-2026-0861: memalign: reinstate alignment overflow check (CVE-2026-0861)
Patch1001: glibc-2.42-1001-CVE-2026-0861-b0ec8fb689df-memalign-reinstate-alignment-overflow-check.patch
# CVE-2026-0915: resolv: Fix NSS DNS backend for getnetbyaddr (CVE-2026-0915)
Patch1002: glibc-2.42-1002-CVE-2026-0915-453e6b8dbab9-resolv-fix-nss-dns-backend-for-getnetbyaddr.patch
# CVE-2025-15281: posix: Reset wordexp_t fields with WRDE_REUSE (CVE-2025-15281 / BZ 33814)
Patch1003: glibc-2.42-1003-CVE-2025-15281-cbf39c26b258-posix-reset-wordexp-t-fields-with-wrde-reuse-bz-33814.patch
# CVE-2025-15281: posix: Run tst-wordexp-reuse-mem test
Patch1004: glibc-2.42-1004-CVE-2025-15281-1a19d5a507eb-posix-run-tst-wordexp-reuse-mem-test.patch
# CVE-2026-4437: resolv: Count records correctly (CVE-2026-4437)
Patch1005: glibc-2.42-1005-CVE-2026-4437-8e863fb1c923-resolv-count-records-correctly.patch
# CVE-2026-4046: Use pending character state in IBM1390, IBM1399 character sets (CVE-2026-4046)
Patch1006: glibc-2.42-1006-CVE-2026-4046-f13c1bb0f97f-use-pending-character-state-in-ibm1390-ibm1399-character-sets.patch
# CVE-2026-5928: libio: Fix ungetwc operating on byte stream [BZ #33998]
Patch1007: glibc-2.42-1007-CVE-2026-5928-b4bca35ab9e7-libio-fix-ungetwc-operating-on-byte-stream.patch
# CVE-2026-5450: stdio-common: Fix buffer overflow in scanf %mc [BZ #34008]
Patch1008: glibc-2.42-1008-CVE-2026-5450-4ebd33dd77ea-stdio-common-fix-buffer-overflow-in-scanf-mc.patch
# NiceOS glibc stable security backports END

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

Provides:       rtld(GNU_HASH)
Provides:       /sbin/ldconfig
Provides:       glibc-common
Provides:       glibc-tools
Provides:       glibc-iconv
Provides:       glibc-i18n

Requires:       filesystem
Requires:       tzdata
Requires:       %{name}-libs = %{version}-%{release}

%description
The GNU C Library (glibc) is the core C runtime library for GNU/Linux systems.
It provides the standard C library and other essential runtime components
required by most programs.

%description -l ru
GNU C Library (glibc) — базовая библиотека времени выполнения C для GNU/Linux.
Она предоставляет стандартную библиотеку C и другие критически важные компоненты,
необходимые большинству программ.

%package        libs
Summary:        GNU C runtime libraries
Summary(ru):    Библиотеки времени выполнения GNU C
Conflicts:      %{name} < 2.36-5

%description -n %{name}-libs
This package contains the shared runtime libraries from glibc that are required
to run programs linked against the GNU C Library.

%description -l ru -n %{name}-libs
Этот подпакет содержит разделяемые библиотеки времени выполнения glibc,
необходимые для запуска программ, скомпилированных с GNU C Library.

%package        devel
Summary:        Development files for glibc
Summary(ru):    Файлы для разработки с glibc
Requires:       %{name} = %{version}-%{release}
Provides:       glibc-headers = %{version}-%{release}

%description -n %{name}-devel
This subpackage contains headers and other development files for building
software against the GNU C Library (glibc).

%description -l ru -n %{name}-devel
Этот подпакет содержит заголовочные файлы и другие файлы разработки для сборки
программного обеспечения с использованием GNU C Library (glibc).

%if %{with 32bit}
%{package_32bit}
%endif

%prep
%setup -q

%patch -P 0 -p1
# NiceOS glibc stable security backports apply BEGIN
%patch -P 1001 -p1
%patch -P 1002 -p1
%patch -P 1003 -p1
%patch -P 1004 -p1
%patch -P 1005 -p1
%patch -P 1006 -p1
%patch -P 1007 -p1
%patch -P 1008 -p1
# NiceOS glibc stable security backports apply END
%{__install} -vdm 755 %{_builddir}/%{name}-build

# RU: Не предоставляем (Provides) версии библиотек с символом GLIBC_PRIVATE напрямую.
# EN: Do not explicitly provide versioned libraries with GLIBC_PRIVATE.
%global __find_provides %{_builddir}/%{name}-%{version}/find_provides.sh
%global __find_requires %{_builddir}/%{name}-%{version}/find_requires.sh

# RU: Создаём скрипты find-provides/find-requires, чтобы отфильтровать ошибки GLIBC_PRIVATE.
# EN: Create find-provides/find-requires scripts to filter out GLIBC_PRIVATE noise.
cat > find_provides.sh << _EOF
#! /bin/sh
if [ -d /tools ]; then
  /tools/lib/rpm/find-provides | grep -v GLIBC_PRIVATE
else
  %{_libdir}/rpm/find-provides | grep -v GLIBC_PRIVATE
fi
exit 0
_EOF
chmod +x find_provides.sh

cat > find_requires.sh << _EOF
#! /bin/sh
if [ -d /tools ]; then
  /tools/lib/rpm/find-requires %{buildroot} %{glibc_target_cpu} | grep -v GLIBC_PRIVATE
else
  %{_libdir}/rpm/find-requires %{buildroot} %{glibc_target_cpu} | grep -v GLIBC_PRIVATE
fi
_EOF
chmod +x find_requires.sh

%build
%niceos_build_begin

%global optflags_glibc -O2 -fstack-protector-strong -D_FORTIFY_SOURCE=2 -fstack-clash-protection -Wformat -Werror=format-security -Wtrampolines -fno-common
%global ldflags_glibc -Wl,-z,relro -Wl,-z,now -Wl,-z,noexecstack

export CFLAGS="%{optflags_glibc}"
export CXXFLAGS="%{optflags_glibc}"
export LDFLAGS="%{ldflags_glibc}"

mkdir build64
pushd build64
echo "rootsbindir=/usr/sbin" > configparms
%configure64 --prefix=/usr                            \
             --disable-werror                         \
             --enable-kernel=5.4                      \
             --enable-stack-protector=strong          \
             --disable-nscd                           \
             libc_cv_slibdir=/usr/lib
%make
popd

%if %{with 32bit}
mkdir build32
pushd build32
echo "rootsbindir=/usr/sbin" > configparms

export CC="gcc -m32"
export CXX="g++ -m32"
../configure                             \
      --prefix=/usr                      \
      --host=i686-pc-linux-gnu           \
      --build=$(../scripts/config.guess) \
      --enable-kernel=5.4                \
      --disable-nscd                     \
      --libdir=/usr/lib32                \
      --libexecdir=/usr/lib32            \
      libc_cv_slibdir=/usr/lib32

%make
%endif

%niceos_build_end

%install
%niceos_install_begin

pushd build64
sed '/test-installation/s@$(PERL)@echo not running@' -i ../Makefile
make DESTDIR=%{buildroot} install
sed '/RTLDLIST=/s@/usr@@g' -i %{buildroot}/usr/bin/ldd
find %{buildroot}/usr/lib -type f -name "*.so.*" -print -exec chmod -v 755 {} +
sleep 5
for lib in $(find %{buildroot}/usr/lib -type f -name "*.so.*"); do
    if file "$lib" | grep -q "ELF 32-bit"; then
        echo "ERROR: !!!!Found a 32-bit library in /usr/lib: $lib" >&2
        file "$lib" >&2
        exit 1
    fi
done
popd

%if %{with 32bit}
pushd build32
mkdir -pv %{buildroot}/usr/lib32/

make DESTDIR=$PWD/DESTDIR install
cp -avp DESTDIR/usr/lib32 %{buildroot}/usr/
install -vm644 DESTDIR/usr/include/gnu/{lib-names,stubs}-32.h \
               %{buildroot}/usr/include/gnu/

find %{buildroot}/usr/lib32 -type f -name "*.so.*" -print -exec chmod -v 755 {} +
for lib in $(find %{buildroot}/usr/lib32 -type f -name "*.so.*"); do
    if file "$lib" | grep -q "ELF 64-bit"; then
        echo "ERROR: !!!Found a 64-bit library in /usr/lib32: $lib" >&2
        file "$lib" >&2
        exit 1
    fi
done
popd
%endif

mkdir -pv %{buildroot}/usr/lib/locale

cp -v %{SOURCE2} %{buildroot}%{_sysconfdir}
cp -v %{SOURCE1} %{buildroot}%{_sbindir}
mkdir -pv %{buildroot}/usr/lib/rpm/macros.d/
cp -v %{SOURCE3} %{buildroot}/usr/lib/rpm/macros.d/

rm -rf %{buildroot}%{_infodir}

%if %{with 32bit}
ln -s /usr/lib32/ld-linux.so.2  %{buildroot}/usr/lib/ld-lsb.so.3
ln -s /usr/lib/ld-lsb.so.3 %{buildroot}/usr/lib/ld-linux.so.2
%endif

# RU: Создаём файл конфигурации nsswitch.conf.
# EN: Create the nsswitch.conf configuration file.
cat > %{buildroot}/etc/nsswitch.conf << "EOF"
# RU: Файл создан: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# EN: File created by: NICE SOFT GROUP LLC (NICEOS) 5024245440 <niceos@ncsgp.ru>
# RU: Описание: порядок поиска данных о пользователях/группах/хостах и др.
# EN: Description: lookup order for users/groups/hosts and other system databases.

passwd: files systemd
group: files systemd
shadow: files systemd

hosts: mymachines resolve [!UNAVAIL=return] files myhostname dns
networks: files

protocols: files
services: files
ethers: files
rpc: files
EOF

# RU: Создаём базовый файл конфигурации ld.so.conf.
# EN: Create the base ld.so.conf configuration file.
cat > %{buildroot}/etc/ld.so.conf << "EOF"
# RU: Файл создан: ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
# EN: File created by: NICE SOFT GROUP LLC (NICEOS) 5024245440 <niceos@ncsgp.ru>
# RU: Описание: пути поиска библиотек для динамического компоновщика (ld.so).
# EN: Description: library search paths for the dynamic linker (ld.so).

/usr/local/lib
%if %{with 32bit}
/usr/lib32
%endif
EOF

# RU: Добавляем поддержку include-директории /etc/ld.so.conf.d.
# EN: Enable includes from /etc/ld.so.conf.d.
cat >> %{buildroot}/etc/ld.so.conf << "EOF"
# RU: Дополнено: включение конфигураций из /etc/ld.so.conf.d/*.conf.
# EN: Extended: include configuration snippets from /etc/ld.so.conf.d/*.conf.

include /etc/ld.so.conf.d/*.conf
EOF
mkdir -pv %{buildroot}/etc/ld.so.conf.d

mkdir -p %{buildroot}/usr/lib/locale
%{buildroot}/usr/bin/localedef --prefix=%{buildroot} -i POSIX -f UTF-8 C.UTF-8 2> /dev/null || true
%{buildroot}/usr/bin/localedef --prefix=%{buildroot} -i en_US -f ISO-8859-1 en_US
%{buildroot}/usr/bin/localedef --prefix=%{buildroot} -i en_US -f UTF-8 en_US.UTF-8
%{buildroot}/usr/bin/localedef --prefix=%{buildroot} -i ru_RU -f UTF-8 ru_RU.UTF-8

%niceos_install_end

%check
cd build
make %{?_smp_mflags} check || :

# RU: Эти 2 постоянных ложноположительных результата считаем допустимыми.
# EN: These 2 persistent false positives are considered acceptable.
# RU: XPASS для: elf/tst-protected1a и elf/tst-protected1b
# EN: XPASS for: elf/tst-protected1a and elf/tst-protected1b
[ $(grep ^XPASS tests.sum | wc -l) -ne 2 -a $(grep "^XPASS: elf/tst-protected1[ab]" tests.sum | wc -l) -ne 2 ] && exit 1 || :

# RU: FAIL (плавающие) в chroot, но PASS в контейнере:
# EN: FAIL (intermittent) in chroot but PASS in container:
# RU: posix/tst-spawn3 и stdio-common/test-vfprintf
# EN: posix/tst-spawn3 and stdio-common/test-vfprintf
n=0

grep "^FAIL: c++-types-check" tests.sum >/dev/null && n=$((n+1)) || :
# RU: Может падать в chroot.
# EN: Can fail in chroot.
grep "^FAIL: io/tst-fchownat" tests.sum >/dev/null && n=$((n+1)) || :
grep "^FAIL: malloc/tst-tcfree2" tests.sum >/dev/null && n=$((n+1)) || :
# RU: Может срабатывать таймаут.
# EN: Can timeout.
grep "^FAIL: nptl/tst-mutex10" tests.sum >/dev/null && n=$((n+1)) || :
# RU: Может падать в chroot.
# EN: Can fail in chroot.
grep "^FAIL: nptl/tst-setuid3" tests.sum >/dev/null && n=$((n+1)) || :
grep "^FAIL: stdlib/tst-secure-getenv" tests.sum >/dev/null && n=$((n+1)) || :
grep "^FAIL: support/tst-support_descriptors" tests.sum >/dev/null && n=$((n+1)) || :
# RU: Подробнее о тестах glibc: https://sourceware.org/glibc/wiki/Testing/Testsuite
# EN: More about glibc tests: https://sourceware.org/glibc/wiki/Testing/Testsuite
grep "^FAIL: nptl/tst-eintr1" tests.sum >/dev/null && n=$((n+1)) || :
# RU: Возникает, когда ядро не успевает «подбирать» завершающиеся потоки.
# EN: This happens when the kernel fails to reap exiting threads fast enough.
# RU: В итоге pthread_create в тесте может вернуть EAGAIN.
# EN: Eventually pthread_create in the test may return EAGAIN.

# RU: Проверяем точное количество FAIL-результатов.
# EN: Check for the exact number of FAIL results.
[ $(grep ^FAIL tests.sum | wc -l) -ne $n ] && exit 1 || :

%files
%defattr(-,root,root)
%{_libdir}/locale/*
%dir %{_sysconfdir}/ld.so.conf.d
%config(noreplace) %{_sysconfdir}/nsswitch.conf
%config(noreplace) %{_sysconfdir}/ld.so.conf
%config(noreplace) %{_sysconfdir}/rpc
%attr(0644,root,root) %config(missingok,noreplace) %{_sysconfdir}/ld.so.cache
%config %{_sysconfdir}/locale-gen.conf
%{_sbindir}/*
%{_bindir}/*
%{_libexecdir}/*
%{_datadir}/i18n/charmaps/*
%{_datadir}/i18n/locales/*
%{_datadir}/locale/locale.alias
%{_libdir}/audit/*
%{_libdir}/libpcprofile.so
%{_libdir}/gconv/*
%{_bindir}/iconv
%{_sbindir}/iconvconfig
%{_datadir}/locale/*/LC_MESSAGES/*
%{_localstatedir}/lib/nss_db/Makefile
%{_libdir}/rpm/macros.d/macros.ldconfig

%files libs
%defattr(-,root,root)
%{_libdir}/*.so
%{_libdir}/*.so.*
%exclude %{_libdir}/libpcprofile.so

%files devel
%defattr(-,root,root)
%{_includedir}/*
%{_prefix}/lib/*.a
%{_prefix}/lib/*.o

%if %{with 32bit}
%files_32bit
%endif

%post -p /sbin/ldconfig

%post libs -p /sbin/ldconfig
%postun libs -p /sbin/ldconfig

%posttrans -p %{_sbindir}/iconvconfig

%postun
/sbin/ldconfig
if [ -e %{_lib64dir}/gconv/gconv-modules.cache ]; then
  rm %{_lib64dir}/gconv/gconv-modules.cache
fi

%changelog
* Sun May 24 2026 Stanislav Belikov <niceos@ncsgp.ru> - 2.42-3
- Backport upstream glibc 2.42 stable security fixes for CVE-2026-5450, CVE-2026-5928.
- Keep glibc on the NiceOS 5.2 2.42.x ABI line; do not bump Version.
- Added security backport patches:
  - Patch1007: glibc-2.42-1007-CVE-2026-5928-b4bca35ab9e7-libio-fix-ungetwc-operating-on-byte-stream.patch (CVE-2026-5928; b4bca35ab9e7).
  - Patch1008: glibc-2.42-1008-CVE-2026-5450-4ebd33dd77ea-stdio-common-fix-buffer-overflow-in-scanf-mc.patch (CVE-2026-5450; 4ebd33dd77ea).
* Wed Apr 29 2026 Stanislav Belikov <niceos@ncsgp.ru> - 2.42-2
- Backport upstream glibc 2.42 stable security fixes for CVE-2026-0861, CVE-2025-15281, CVE-2026-0915, CVE-2026-4046, CVE-2026-4437.
- Keep glibc on the NiceOS 5.2 2.42.x ABI line; do not bump Version.
- Added security backport patches:
  - Patch1001: glibc-2.42-1001-CVE-2026-0861-b0ec8fb689df-memalign-reinstate-alignment-overflow-check.patch (CVE-2026-0861; b0ec8fb689df).
  - Patch1002: glibc-2.42-1002-CVE-2026-0915-453e6b8dbab9-resolv-fix-nss-dns-backend-for-getnetbyaddr.patch (CVE-2026-0915; 453e6b8dbab9).
  - Patch1003: glibc-2.42-1003-CVE-2025-15281-cbf39c26b258-posix-reset-wordexp-t-fields-with-wrde-reuse-bz-33814.patch (CVE-2025-15281; cbf39c26b258).
  - Patch1004: glibc-2.42-1004-CVE-2025-15281-1a19d5a507eb-posix-run-tst-wordexp-reuse-mem-test.patch (CVE-2025-15281; 1a19d5a507eb).
  - Patch1005: glibc-2.42-1005-CVE-2026-4437-8e863fb1c923-resolv-count-records-correctly.patch (CVE-2026-4437; 8e863fb1c923).
  - Patch1006: glibc-2.42-1006-CVE-2026-4046-f13c1bb0f97f-use-pending-character-state-in-ibm1390-ibm1399-character-sets.patch (CVE-2026-4046; f13c1bb0f97f).
* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 2.42-1
- Initial build for NICE OS
  Первая сборка для НАЙС.ОС
