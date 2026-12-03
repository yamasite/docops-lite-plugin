# Start the Example Service

## Goal

Start the example service locally.

## Preconditions

Docker is installed and port 8080 is available.

## Inputs

Use the `example/service:latest` image.

## Steps

```bash
docker run -p 8080:8080 example/service:latest
```

## Success

The service is ready when `http://localhost:8080` returns a response.

## Failure Recovery

Retry the command after resolving any port conflict.

## Side Effects

The command downloads an image and starts a container.

## Retry And Termination

Do not start a duplicate container. Stop the foreground process after the
check.
