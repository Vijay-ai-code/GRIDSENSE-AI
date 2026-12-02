const express = require('express');
const { z } = require('zod');
const { getDb } = require('../db');
const { validateBody } = require('../middleware/validate');
const { predictGridRisk } = require('../services/mlClient');
const { evaluateAlerts } = require('../services/alertEngine');

const router = express.Router();

const scenarioSchema = z.object({
  scenario_name: z.string().max(100).optional().default('Operational Scenario'),
  solar_mw: z.coerce.number().min(0, 'Solar generation must be >= 0 MW').max(5000, 'Solar generation must be <= 5000 MW'),
  wind_mw: z.coerce.number().min(0, 'Wind generation must be >= 0 MW').max(5000, 'Wind generation must be <= 5000 MW'),
  load_mw: z.coerce.number().positive('Load demand must be > 0 MW').max(10000, 'Load demand must be <= 10000 MW'),
  voltage_pu: z.coerce.number().min(0.5, 'Voltage must be >= 0.5 pu').max(1.5, 'Voltage must be <= 1.5 pu'),
  frequency_hz: z.coerce.number().min(45.0, 'Frequency must be >= 45.0 Hz').max(65.0, 'Frequency must be <= 65.0 Hz'),
  reactive_power_mvar: z.coerce.number().min(-1000, 'Reactive power must be >= -1000 MVAr').max(2000, 'Reactive power must be <= 2000 MVAr').optional().default(100),
  renewable_ramp_pct: z.coerce.number().min(0, 'Ramp rate must be >= 0%').max(100, 'Ramp rate must be <= 100%').optional().default(0),
  load_variation_pct: z.coerce.number().min(0, 'Load variation must be >= 0%').max(100, 'Load variation must be <= 100%').optional().default(0),
  notes: z.string().max(500).optional().default('')
});

router.post('/', validateBody(scenarioSchema), async (req, res, next) => {
  try {
    const db = getDb();
    const scenarioData = req.validatedBody;

    const scenario = await db.createScenario(scenarioData);

    const mlResult = await predictGridRisk(scenario);

    const prediction = await db.createPrediction({
      scenario_id: scenario.id,
      risk_score: mlResult.riskScore,
      risk_level: mlResult.riskLevel,
      confidence: mlResult.ensemble_agreement ?? mlResult.confidence,
      ensemble_agreement: mlResult.ensemble_agreement,
      agreement_note: mlResult.agreement_note,
      is_out_of_distribution: mlResult.is_out_of_distribution,
      out_of_distribution_warnings: mlResult.out_of_distribution_warnings,
      contributing_factors: mlResult.contributingFactors,
      mitigation_notes: mlResult.mitigationNotes,
      model_version: mlResult.modelVersion,
      model_status: mlResult.modelStatus
    });

    const generatedAlerts = evaluateAlerts(scenario, prediction);
    const savedAlerts = [];
    for (const alertData of generatedAlerts) {
      const saved = await db.createAlert({
        prediction_id: prediction.id,
        severity: alertData.severity,
        message: alertData.message,
        related_parameter: alertData.related_parameter
      });
      savedAlerts.push(saved);
    }

    res.status(201).json({
      success: true,
      data: {
        scenario,
        prediction: {
          ...prediction,
          scenario
        },
        alerts: savedAlerts
      }
    });
  } catch (err) {
    next(err);
  }
});

router.get('/', async (req, res, next) => {
  try {
    const db = getDb();
    const limit = Number(req.query.limit) || 50;
    const riskLevel = req.query.riskLevel || null;

    const list = await db.getPredictions({ limit, riskLevel });
    res.json({
      success: true,
      count: list.length,
      data: list
    });
  } catch (err) {
    next(err);
  }
});

router.get('/:id', async (req, res, next) => {
  try {
    const db = getDb();
    const id = Number(req.params.id);
    const item = await db.getPredictionById(id);

    if (!item) {
      return res.status(404).json({ error: 'NotFound', message: `Prediction #${id} not found.` });
    }

    res.json({
      success: true,
      data: item
    });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
