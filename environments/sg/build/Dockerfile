FROM eclipse-temurin:25-jre@sha256:daac5882d913911e9e6a8636545b89fa774963a97a2f18f57825d288246ff15a AS jre
FROM node:22-bookworm-slim@sha256:c88745c2d38bc82ba20d2bdfdb18423b1d2b8968dbcfc6dbae140044ed14b31e AS node
FROM postgres:17.12@sha256:2c8b5bd9fc09bfde001dd6a6f7cd19294a20be098d555b64c945a1de8a233a49
COPY --from=jre /opt/java/openjdk /opt/java/openjdk
COPY --from=node /usr/local/bin/node /usr/local/bin/node
RUN useradd -r -m -d /srv/fineract -s /usr/sbin/nologin bank && /opt/java/openjdk/bin/java -version && node --version
WORKDIR /srv/fineract
COPY --chmod=644 fineract.jar web.mjs ./
COPY --chmod=755 start.sh /usr/local/bin/boot-fineract
COPY web/ ./web/
RUN chmod 711 /srv/fineract && chmod -R a+rX web
HEALTHCHECK --start-period=180s --interval=20s --timeout=8s --retries=4 CMD gosu nobody node -e 'Promise.all(["http://127.0.0.1:18443/fineract-provider/actuator/info","http://127.0.0.1:"+process.env.APP_PORT+"/config.json"].map(async u=>{if(!(await fetch(u,{signal:AbortSignal.timeout(5500)})).ok) process.exit(1)}))'
ENTRYPOINT ["/usr/local/bin/boot-fineract"]
CMD []
