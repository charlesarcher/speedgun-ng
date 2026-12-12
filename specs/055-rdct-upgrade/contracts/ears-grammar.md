# EARS Grammar Contract

## Classes

The grammar keeps six classes: ubiquitous, event_driven, state_driven, optional_feature, unwanted_behavior, complex.

## Cardinality

A record has zero or more preconditions and zero or one trigger. The record has exactly one system name and one or more system responses. A complex record carries more than one keyword and at most three preconditions.

## Local tightenings

The one-obligation rule, the 25-word cap, and the ambiguous-word list are speedgun-ng tightenings. They are not EARS rules. They make one record map to one verifier.

## System registry

`datamodel/requirements/systems.yaml` lists the accepted actor nouns. Each name has a reason in that file. An actor outside the registry is reported and counted. The gate does not pin it as a failure.
