import os
import re
import requests

FILE_NAME = os.environ['FILE_NAME']

# NOTE: all other prefixes (rdfs, owl, schema, iop, puv, sosa, skos) are declared
# in the ConceptScheme sheet and written by xls2rdf: do not repeat them here.
RENDERING_UPDATE = """@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

iop:constrains  a     owl:ObjectProperty ;
        rdfs:comment  "A Constraint constrains an Entity having a role in the Variable description." ;
        rdfs:domain   iop:Constraint ;
        rdfs:label    "constrains" ;
        rdfs:range    iop:Entity .

iop:hasConstraint  a  owl:ObjectProperty ;
        rdfs:comment  "A Variable has a Constraint, that confines an Entity involved in the observation." ;
        rdfs:domain   iop:Variable ;
        rdfs:label    "hasConstraint" ;
        rdfs:range    iop:Constraint .

iop:hasContextObject  a  owl:ObjectProperty ;
        rdfs:comment  "A Variable has an Entity that provides additional background information regarding the ObjectOfInterest." ;
        rdfs:domain   iop:Variable ;
        rdfs:label    "hasContextObject" ;
        rdfs:range    iop:Entity .

iop:hasMatrix  a            owl:ObjectProperty ;
        rdfs:comment        "A Variable might have an Entity in which the ObjectOfInterest is contained." ;
        rdfs:domain         iop:Variable ;
        rdfs:label          "hasMatrix" ;
        rdfs:range          iop:Entity ;
        rdfs:subPropertyOf  iop:hasContextObject .

iop:hasObjectOfInterest
        a             owl:ObjectProperty ;
        rdfs:comment  "A Variable has an Entity whose Property is observed." ;
        rdfs:domain   iop:Variable ;
        rdfs:label    "hasObjectOfInterest" ;
        rdfs:range    iop:Entity .

iop:hasProperty  a    owl:ObjectProperty ;
        rdfs:comment  "A Variable has a Property that characterizes an Entity." ;
        rdfs:domain   iop:Variable ;
        rdfs:label    "hasProperty" ;
        rdfs:range    iop:Property .

puv:uom
  a owl:ObjectProperty ;
  rdfs:comment "scale or unit of measurement" ;
  rdfs:label "unit-of-measurement" ;
  rdfs:range puv:UnitOfMeasurement .

puv:statistic
  a owl:ObjectProperty ;
  rdfs:comment "statistical treatment" ;
  rdfs:domain puv:Parameter ;
  rdfs:label "statistic" ;
  rdfs:range puv:ParameterStatistic .

puv:method
  a owl:ObjectProperty ;
  rdfs:comment "method used to measure the value" ;
  rdfs:label "method" ;
  rdfs:range puv:Method .

sosa:madeBySensor
  a owl:ObjectProperty ;
  rdfs:label "made by sensor"@en ;
  skos:definition "Relation between an Observation and the Sensor which made the Observation."@en ;
  rdfs:comment "Relation between an Observation and the Sensor which made the Observation."@en ;
  schema:domainIncludes sosa:Observation ;
  schema:rangeIncludes sosa:Sensor ;
  owl:inverseOf sosa:madeObservation ;
  rdfs:isDefinedBy sosa: .

# The vocabulary is both a SKOS concept scheme and an OWL ontology (needed by OntoPortal/FAIR metadata).
# Keep this here, NOT as an rdf:type row in the sheet: an explicit rdf:type row makes xls2rdf drop
# skos:ConceptScheme and the skos:hasTopConcept / skos:topConceptOf statements.
<http://vocabs.lter-europe.net/EnvThes/> a owl:Ontology .
"""

vocab_file = open(f"./{FILE_NAME}.ttl", "r")
vocab = vocab_file.read()
vocab_file.close()

vocab = vocab.replace("@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .", RENDERING_UPDATE)

# Fix datatypes of the ConceptScheme header values (xls2rdf -l en tags every header literal with @en).
# Concept-level dates are already typed via the "dct:created^^xsd:date" column headers, so only the header matches.
vocab = re.sub(r'dct:(created|modified) "(\d{4}-\d{2}-\d{2})"@en', r'dct:\1 "\2"^^xsd:date', vocab)
vocab = re.sub(r'owl:versionInfo "([^"]+)"@en', r'owl:versionInfo "\1"', vocab)
vocab = re.sub(r'vann:preferredNamespacePrefix "([^"]+)"@en', r'vann:preferredNamespacePrefix "\1"', vocab)
vocab = vocab.replace('dct:language "en"@en', 'dct:language <http://id.loc.gov/vocabulary/iso639-1/en>')

# Safety net: if xls2rdf did not expand the mod: prefix, it writes <mod:competencyQuestion> as a bogus IRI.
vocab = vocab.replace('<mod:competencyQuestion>', '<https://w3id.org/mod#competencyQuestion>')

vocab_file = open(f"./{FILE_NAME}.ttl", "w")
vocab_file.write(vocab)
vocab_file.close()
