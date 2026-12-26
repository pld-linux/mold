#
# Conditional build:
%bcond_without	tests		# build without tests

%define		crates_ver	3.1.0

Summary:	mold: A Modern Linker
Name:		mold
Version:	3.1.0
Release:	1
License:	MIT
Group:		Development/Libraries
Source0:	https://github.com/rui314/mold/archive/v%{version}/%{name}-%{version}.tar.gz
# Source0-md5:	bd1467d3bc3cf7d4ca2fb5f9ca4d0ec1
# cd mold-%%{version}
# cargo vendor
# mkdir mold-crates-%%{crates_ver}; mv vendor mold-crates-%%{crates_ver}
# tar cJf mold-crates-%%{crates_ver}.tar.xz mold-crates-%%{crates_ver}
Source1:	%{name}-crates-%{crates_ver}.tar.xz
# Source1-md5:	d9fb659c0cebc8afab879495284a2fd3
URL:		https://github.com/rui314/mold
BuildRequires:	cargo
%{?with_tests:BuildRequires:	glibc-static}
BuildRequires:	libatomic-devel
BuildRequires:	pkgconfig
BuildRequires:	rpmbuild(macros) >= 2.074
BuildRequires:	rust >= 1.95
BuildRequires:	tar >= 1:1.22
BuildRequires:	xz
BuildRequires:	zlib-devel
BuildRequires:	zstd-devel
%{?rust_req}
ExclusiveArch:	%{rust_arches}
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
mold is a faster drop-in replacement for existing Unix linkers. It is
several times faster than LLVM lld linker, the second-fastest
open-source linker which I originally created a few years ago. mold is
created for increasing developer productivity by reducing build time
especially in rapid debug-edit-rebuild cycles.

%prep
%setup -q -a1

%{__mv} %{name}-crates-%{crates_ver}/vendor .

# use our offline registry; kept apart from the project's own .cargo/config.toml
export CARGO_HOME="$(pwd)/.cargo-home"

mkdir -p "$CARGO_HOME"
cat >"$CARGO_HOME/config.toml" <<EOF
[source.crates-io]
replace-with = 'vendored-sources'

[source.vendored-sources]
directory = '$PWD/vendor'
EOF

%build
export CARGO_HOME="$(pwd)/.cargo-home"
export ZSTD_SYS_USE_PKG_CONFIG=1

%cargo_build --frozen

%if %{with tests}
%cargo_test
%endif

%install
rm -rf $RPM_BUILD_ROOT

PREFIX=%{_prefix} \
DESTDIR=$RPM_BUILD_ROOT \
CARGO_TARGET_DIR=$PWD/%{cargo_targetdir}/%{rust_target} \
./install-mold.sh

%clean
rm -rf $RPM_BUILD_ROOT

%files
%defattr(644,root,root,755)
%doc LICENSE README.md docs/*.md
%attr(755,root,root) %{_bindir}/ld.mold
%attr(755,root,root) %{_bindir}/ld64.mold
%attr(755,root,root) %{_bindir}/mold
%attr(755,root,root) %{_bindir}/mold-lib
%attr(755,root,root) %{_bindir}/mold-link
%dir %{_libexecdir}/mold
%attr(755,root,root) %{_libexecdir}/mold/ld
%{_mandir}/man1/mold.1*
%{_mandir}/man1/ld.mold.1*
