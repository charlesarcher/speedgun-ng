FROM rockylinux/rockylinux:10

ARG CMAKE_VERSION=4.5.1

RUN dnf -y install dnf-plugins-core && \
    dnf config-manager --set-enabled crb && \
    dnf -y install \
      gcc gcc-c++ git make ninja-build lld doxygen lcov gzip diffutils \
      ccache autoconf automake libtool patch curl clang clang-tools-extra \
      libtsan tar zstd python3 && \
    dnf clean all

RUN curl -fsSL "https://github.com/Kitware/CMake/releases/download/v${CMAKE_VERSION}/cmake-${CMAKE_VERSION}-linux-x86_64.tar.gz" \
    | tar -xz -C /usr/local --strip-components=1 && \
    cmake --version

RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh && \
    uv python install 3.12
