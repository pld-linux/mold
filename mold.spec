#
# Conditional build:
%bcond_without	tests		# build without tests

%define		crates_ver	3.0.0

Summary:	mold: A Modern Linker
Name:		mold
Version:	3.0.0
Release:	1
License:	MIT
Group:		Development/Libraries
Source0:	https://github.com/rui314/mold/archive/v%{version}/%{name}-%{version}.tar.gz
# Source0-md5:	a7e43d23f63338e06c6927c6d1d36c01
# cd mold-%%{version}
# cargo vendor
# mkdir mold-crates-%%{crates_ver}; mv vendor mold-crates-%%{crates_ver}
# tar cJf mold-crates-%%{crates_ver}.tar.xz mold-crates-%%{crates_ver}
Source1:	%{name}-crates-%{crates_ver}.tar.xz
# Source1-md5:	ac411fb797609bd4bb73949a73ca999d
URL:		https://github.com/rui314/mold
BuildRequires:	cargo
%{?with_tests:BuildRequires:	glibc-static}
BuildRequires:	pkgconfig
BuildRequires:	rpmbuild(macros) >= 2.050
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

[source."git+https://github.com/rui314/mimalloc_rust?rev=3979460494f1cd1e7f936cb8e10f41e927c9f698"]
git = "https://github.com/rui314/mimalloc_rust"
rev = "3979460494f1cd1e7f936cb8e10f41e927c9f698"
replace-with = 'vendored-sources'

[source.vendored-sources]
directory = '$PWD/vendor'
EOF

%build
export CARGO_HOME="$(pwd)/.cargo-home"
export MOLD_LIBDIR=%{_libdir}
export PKG_CONFIG_ALLOW_CROSS=1
export ZSTD_SYS_USE_PKG_CONFIG=1

%cargo_build --frozen -p mold-cli

%if %{with tests}
# same flags as %%cargo_build, otherwise cargo rebuilds mold without debuginfo
CC="%{__cc}" \
CFLAGS="%{rpmcppflags} %{rpmcflags}" \
LDFLAGS="%{rpmldflags}" \
RUSTFLAGS="%{rpmrustflags}" \
%{__cargo} %{__cargo_common_opts} test --frozen --release \
	--target %{rust_target} --target-dir %{cargo_targetdir}
%endif

%install
rm -rf $RPM_BUILD_ROOT

PREFIX=%{_prefix} \
MOLD_LIBDIR=%{_libdir} \
DESTDIR=$RPM_BUILD_ROOT \
CARGO_TARGET_DIR=$PWD/%{cargo_targetdir}/%{rust_target} \
./install-mold.sh

%clean
rm -rf $RPM_BUILD_ROOT

%files
%defattr(644,root,root,755)
%doc LICENSE README.md docs/*.md
%attr(755,root,root) %{_bindir}/ld.mold
%attr(755,root,root) %{_bindir}/mold
%dir %{_libdir}/mold
%{_libdir}/mold/mold-wrapper.so
%dir %{_libexecdir}/mold
%attr(755,root,root) %{_libexecdir}/mold/ld
%{_mandir}/man1/mold.1*
%{_mandir}/man1/ld.mold.1*
