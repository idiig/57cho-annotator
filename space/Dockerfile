# Hugging Face Space (Docker SDK) serving the 近代文語UniDic API for the GitHub Pages site.
# The dictionary (CC BY-NC-SA 4.0, NINJAL) is downloaded at build time and is not stored in either repository.
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends curl unzip ca-certificates \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "fugashi>=1.3"

ARG UNIDIC_URL=https://clrd.ninjal.ac.jp/unidic_archive/2512/unidic-kindai-bungo-v202512.zip
RUN mkdir -p /dict && curl -fL "$UNIDIC_URL" -o /tmp/unidic.zip \
    && unzip -q /tmp/unidic.zip -d /tmp/unidic && rm /tmp/unidic.zip \
    && mv "$(dirname "$(find /tmp/unidic -name sys.dic | head -1)")"/* /dict/ \
    && rm -rf /tmp/unidic && test -f /dict/sys.dic

ARG REPO=https://raw.githubusercontent.com/idiig/57cho-annotator/main
ADD $REPO/server.py $REPO/index.html $REPO/user-dict.txt /app/
RUN chmod -R a+rX /app /dict

USER 1000
WORKDIR /app
EXPOSE 7860
CMD ["python", "server.py", "--host", "0.0.0.0", "--port", "7860", "--dict", "/dict", \
     "--read-only", "--cors", "https://idiig.github.io"]
