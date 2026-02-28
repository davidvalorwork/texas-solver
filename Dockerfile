FROM ubuntu:22.04

RUN apt-get update && apt-get install -y wget unzip libgomp1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN wget -q https://github.com/bupticybee/TexasSolver/releases/download/v0.2.0/TexasSolver-v0.2.0-Linux.zip -O texassolver.zip && \
    unzip texassolver.zip && \
    rm texassolver.zip && \
    mv TexasSolver-v0.2.0-Linux/* . && \
    rm -r TexasSolver-v0.2.0-Linux && \
    chmod +x console_solver

ENTRYPOINT ["/app/console_solver"]
