FROM python:3.13-alpine
LABEL org.opencontainers.image.source="https://github.com/DevbyAlaa/DFIR-Labs"
WORKDIR /lab
COPY timeline.py events.csv ./
USER 65534:65534
ENTRYPOINT ["python", "timeline.py"]
CMD ["events.csv"]
