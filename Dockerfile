FROM astrocrpublic.azurecr.io/runtime:3.1-14
# FROM quay.io/astronomer/astro-runtime:latest

USER root

RUN apt-get update && apt-get install -y default-jdk && apt-get clean && rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/usr/lib/jvm/default-java

USER astro

RUN pip install --no-cache-dir pyspark==3.4.1