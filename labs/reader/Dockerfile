FROM gcc:14@sha256:5a07fd96b737548c7e4a006560bbec0b7b9ee49903d23b25d0241def7d372567 AS build
WORKDIR /work
COPY src/check.c src/worker.c ./
RUN cc -std=c17 -Wall -Wextra -Werror -O2 -static -o check check.c
RUN cc -std=c17 -Wall -Wextra -Werror -O2 -o dynamic-check check.c
RUN cc -std=c17 -Wall -Wextra -Werror -O2 -static -o worker worker.c

FROM scratch AS missing-loader
COPY --from=build /work/dynamic-check /check
ENTRYPOINT ["/check"]

FROM scratch AS static-check
COPY --from=build /work/check /check
ENTRYPOINT ["/check"]

FROM python:3.12-slim@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76 AS reader
WORKDIR /lab
COPY --from=build /work/check /work/worker /lab/
COPY src/*.py /lab/src/
COPY fixtures/ /lab/fixtures/
ARG IMAGE_REPORT_SLOT=2026-01-01T08:00:00Z
ENV PYTHONDONTWRITEBYTECODE=1 IMAGE_REPORT_SLOT=${IMAGE_REPORT_SLOT}
COPY --chown=10001:10001 state/README.txt /reports/README.txt
RUN chown 10001:10001 /reports && chmod 750 /reports
EXPOSE 8080
USER 10001:10001
CMD ["python", "src/reader.py"]
