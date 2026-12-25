# Member B – Databricks Analytical Data Warehouse
**Member:** Rabab Almakana  
**Student ID:** 202202274  
**Project:** Gym and Fitness Management System

## Overview

Databricks combines and analyses data from the Downtown and Suburb gym branches. The ETL pipeline extracts data from PostgreSQL, cleans and reconciles the data, and creates a star schema for analytical purposes.

## Access Instructions
https://dbc-a8aa09c7-e61a.cloud.databricks.com/?o=7474647328829038S
1. Open the team's Databricks workspace using the workspace link provided by the group.
2. Sign in using the shared group account.
3. Navigate to **Workspace** and open the project notebooks.
4. Use **Catalog** to view the warehouse tables.

## Notebook Execution Order

1. Bronze Layer – extracts raw PostgreSQL data.
2. Staging Layer – cleans data, removes duplicates and excludes unnecessary columns.
3. Data Reconciliation – combines both branches into a consistent structure.
4. Star Schema – creates fact and dimension tables.
5. Analytical Queries – validates and analyses warehouse data.

The five Python notebook exports are available in the team's GitHub repository.

## ETL Refresh

1. Navigate to **Jobs & Pipelines** in Databricks.
2. Open `Gym_ETL_Refresh`.
3. Click **Run now**.
4. Wait until all five tasks complete successfully.

The latest documented successful run took approximately five minutes.

## Database Structure

- `gym_bronze`: original source data.
- `gym_staging`: cleaned and reconciled data.
- `gym_warehouse`: analytical star schema.

## Final Results

- 237 original source records.
- 232 records after cleaning.
- 47 unique customer records.
- 56 final attendance records.
- One fact table and five dimension tables.
- Three analytical queries: attendance by branch, popular classes and attendance by membership plan.
- Zero duplicate keys, null keys or missing relationships in the documented validation checks.

## GitHub Contribution

The five Databricks notebook exports were uploaded to the team's repository using my individual GitHub account, `ra33601`.

