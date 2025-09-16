# Stream Vision

## Introduction

Stream Vision is a fictional new streaming platform that wishes to analyze the Netflix database in order to improve their own services. This project demonstrates the following competencies:

  * Data cleaning (Python + PostgreSQL)
  * Database management (PostgreSQL)
  * Coding with AI connector (Python + Gemini)
  * Data Analytics (PowerBI)
  * Data presentation (PowerBI)

## Data Preparation

The `netflix_title.csv` file was cleaned and filled using a Python script connected to Gemini and PostgreSQL.

Intermediate data tables were created in the database, and AI was used to enrich the dataset by requesting missing release years, as well as director and actor names for the movies and series.

Data **normalization** was also performed during the cleaning to improve data readability, integrity, and redundancy.

## Presentation

The project's insights are visualized in an interactive dashboard created in PowerBI, which is directly connected to our PostgreSQL database. The presentation can be seen [here](./presentation/presentation.pdf).

## Improvements

This project encompassed many aspects, such as AI integration, database, and BI connections. Because of the complexity of the connections and the small scale of the project, some corrections (such as AI hallucinations and automation failures) were performed by hand. In a larger-scale project, a proper testing and correcting framework should be adopted, as a manual and case-specific correction would not be enough.

## Information

Project developed during the Business Analytics program in the ADMN5007 course.

  * Professor: Milton Davila
  * Group: Jessica Sato & Korynne Ong

