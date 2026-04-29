FROM maven:3.8-amazoncorretto-8 AS builder
COPY source-code /build
WORKDIR /build

RUN mvn package -DskipTests=true -s settings.xml -B

FROM openjdk:8u342-slim-buster

COPY --from=builder /build/target/truelicense.jar /app/truelicense.jar
COPY --from=builder /build/config /app/config
WORKDIR /app
CMD ["java","-server","-jar","truelicense.jar"]
