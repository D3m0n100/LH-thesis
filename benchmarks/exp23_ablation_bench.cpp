// Thesis Exp 2 & Exp 3 Controlled Ablation Benchmark
// Links directly against LH production libraries without modifying production code.
#include <QCoreApplication>
#include <QDateTime>
#include <QDir>
#include <QElapsedTimer>
#include <QEventLoop>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QSqlDatabase>
#include <QSqlError>
#include <QSqlQuery>
#include <QTemporaryDir>
#include <QTimer>
#include <algorithm>
#include <cmath>
#include <memory>
#include <random>
#include <vector>

#include "communication/DownloadProfileRunner.h"
#include "communication/VirtualDeviceBackend.h"
#include "core/AsyncDatabaseWorker.h"
#include "core/DataManager.h"
#include "runtime/ParameterController.h"

namespace {

double percentile(std::vector<double> values, double frac)
{
    if (values.empty()) return 0.0;
    std::sort(values.begin(), values.end());
    const size_t idx = std::min(values.size() - 1,
        static_cast<size_t>(std::max(0.0, std::ceil(frac * values.size()) - 1.0)));
    return values[idx];
}

double meanOf(const std::vector<double>& values)
{
    if (values.empty()) return 0.0;
    double sum = 0.0;
    for (double v : values) sum += v;
    return sum / static_cast<double>(values.size());
}

double sdOf(const std::vector<double>& values)
{
    if (values.size() < 2) return 0.0;
    const double m = meanOf(values);
    double sq = 0.0;
    for (double v : values) {
        const double d = v - m;
        sq += d * d;
    }
    return std::sqrt(sq / static_cast<double>(values.size() - 1));
}

// Exp 2A: Controlled ablation of DownloadProfileRunner::runPollLoop
// Compares "fail-fast" vs "retry-timeout" across timeout drop probabilities p.
QJsonObject runExp2aDownloadAblation()
{
    const std::vector<double> dropRates = {0.0, 0.10, 0.20, 0.30, 0.50};
    const int trialsPerRate = 100;
    const int readyOnSuccessCount = 3;
    const int pollIntervalMs = 10;
    const int timeoutMs = 500;
    const QVector<quint16> expected{1};

    QJsonArray rows;
    for (double p : dropRates) {
        for (const QString& policy : {QStringLiteral("fail-fast"), QStringLiteral("retry-timeout")}) {
            std::mt19937 rng(20261205u + static_cast<unsigned>(p * 1000));
            std::bernoulli_distribution dropDist(p);

            int successes = 0;
            int fatalAborts = 0;
            int timeouts = 0;
            std::vector<double> elapsedList;
            elapsedList.reserve(trialsPerRate);

            for (int t = 0; t < trialsPerRate; ++t) {
                QVariantMap params;
                params[QStringLiteral("pollReadFailurePolicy")] = policy;

                int successReads = 0;
                int simClockMs = 0;
                CommErrorCode stopCode = CommErrorCode::NoError;
                bool fatalAbort = false;

                // Measure real wall-clock of runPollLoop with 1ms simulated wait scaling (10ms -> 1ms wall)
                // while tracking simulated protocol time accurately via read latency + interval.
                QElapsedTimer wall;
                wall.start();
                const bool ok = Communication::runPollLoop(
                    params,
                    expected,
                    timeoutMs,
                    pollIntervalMs,
                    [&]() { return false; },
                    [&](int) {},
                    [&](QVector<quint16>& values, CommError& err, bool& shortResp) -> bool {
                        shortResp = false;
                        if (dropDist(rng)) {
                            err = CommError(CommProtocolType::Custom, CommErrorCode::ReceiveTimeout, QStringLiteral("Simulated timeout"));
                            return false;
                        }
                        ++successReads;
                        if (successReads >= readyOnSuccessCount) {
                            values = QVector<quint16>{1};
                        } else {
                            values = QVector<quint16>{0};
                        }
                        return true;
                    },
                    [&](int ms) -> bool {
                        simClockMs += ms;
                        QThread::msleep(1); // 1ms real sleep per poll step
                        return true;
                    },
                    [&](CommErrorCode code) -> bool {
                        stopCode = code;
                        return false;
                    },
                    [&](const CommError& err) -> bool {
                        fatalAbort = true;
                        stopCode = err.code;
                        return false;
                    });

                elapsedList.push_back(static_cast<double>(wall.nsecsElapsed()) / 1e6);
                if (ok) {
                    ++successes;
                } else if (fatalAbort) {
                    ++fatalAborts;
                } else if (stopCode == CommErrorCode::ReceiveTimeout) {
                    ++timeouts;
                }
            }

            const double meanMs = meanOf(elapsedList);
            const double sdMs = sdOf(elapsedList);
            rows.append(QJsonObject{
                {"dropRate", p},
                {"policy", policy},
                {"trials", trialsPerRate},
                {"successes", successes},
                {"successRatePct", (100.0 * successes) / trialsPerRate},
                {"fatalAborts", fatalAborts},
                {"timeouts", timeouts},
                {"meanWallMs", std::round(meanMs * 100.0) / 100.0},
                {"sdWallMs", std::round(sdMs * 100.0) / 100.0},
                {"p5WallMs", std::round(percentile(elapsedList, 0.05) * 100.0) / 100.0},
                {"p50WallMs", std::round(percentile(elapsedList, 0.50) * 100.0) / 100.0},
                {"p95WallMs", std::round(percentile(elapsedList, 0.95) * 100.0) / 100.0},
            });
        }
    }

    // Also measure cancellation priority latency
    QVariantMap cancelParams;
    cancelParams[QStringLiteral("pollReadFailurePolicy")] = QStringLiteral("retry-timeout");
    int readCalls = 0;
    bool cancelledFlag = false;
    CommErrorCode cancelCode = CommErrorCode::NoError;
    QElapsedTimer cancelTimer;
    cancelTimer.start();
    Communication::runPollLoop(
        cancelParams, expected, 2000, 100,
        [&]() { return cancelledFlag; },
        [&](int) {},
        [&](QVector<quint16>&, CommError& err, bool& shortResp) -> bool {
            shortResp = false;
            ++readCalls;
            if (readCalls == 2) cancelledFlag = true;
            err = CommError(CommProtocolType::Custom, CommErrorCode::ReceiveTimeout, QStringLiteral("Timeout"));
            return false;
        },
        [&](int) -> bool { QThread::msleep(1); return !cancelledFlag; },
        [&](CommErrorCode code) -> bool { cancelCode = code; return false; },
        [&](const CommError&) -> bool { return false; });

    return QJsonObject{
        {"trialsPerPoint", trialsPerRate},
        {"readyAfterSuccessReads", readyOnSuccessCount},
        {"results", rows},
        {"cancelTest", QJsonObject{
            {"cancelledCode", static_cast<int>(cancelCode)},
            {"isOperationCancelled", cancelCode == CommErrorCode::OperationCancelled},
            {"wallMs", static_cast<double>(cancelTimer.nsecsElapsed()) / 1e6},
        }},
    };
}

// Subclass VirtualDeviceBackend to inject silent device-side write clamp/rejection (transport ACK=true, value unchanged)
class SilentFaultBackend final : public VirtualDeviceBackend
{
public:
    explicit SilentFaultBackend(double silentFailRate, unsigned seed)
        : m_dist(silentFailRate), m_rng(seed)
    {
    }

    int transportAckCount = 0;
    int injectedSilentDropCount = 0;

    void writePointsAsync(const QHash<QString, QVariant>& writes,
                          int timeoutMs,
                          std::shared_ptr<std::atomic_bool> cancelled,
                          QObject* context,
                          WriteCompletion completed) override
    {
        QHash<QString, QVariant> filtered;
        bool anyDropped = false;
        for (auto it = writes.cbegin(); it != writes.cend(); ++it) {
            if (m_dist(m_rng)) {
                anyDropped = true;
                ++injectedSilentDropCount;
            } else {
                filtered.insert(it.key(), it.value());
            }
        }
        if (anyDropped) {
            ++transportAckCount;
            // Write only non-dropped points to memory, but still emit ACK=true for ALL requested writes
            // to faithfully model "transport write ACK != device acceptance".
            VirtualDeviceBackend::writePointsAsync(
                filtered, timeoutMs, cancelled, context,
                [this, writes, completed = std::move(completed)](bool, QString, QHash<QString, CommError>) {
                    emit writeAcknowledged(writes);
                    if (completed) {
                        completed(true, QString(), {});
                    }
                });
            return;
        }
        ++transportAckCount;
        VirtualDeviceBackend::writePointsAsync(writes, timeoutMs, cancelled, context, std::move(completed));
    }

private:
    std::bernoulli_distribution m_dist;
    std::mt19937 m_rng;
};

// Exp 2B: Write-ACK vs Readback Separation Ablation
QJsonObject runExp2bWriteAckVsReadback()
{
    SilentFaultBackend backend(0.20, 20261205u);
    backend.setSimulatedLatencyMs(1);

    const int paramCount = 5;
    QList<RuntimePointDefinition> ptDefs;
    QList<ParameterDefinition> paramDefs;
    for (int i = 0; i < paramCount; ++i) {
        const QString id = QString("servo.p%1").arg(i);
        RuntimePointDefinition pt;
        pt.id = id;
        pt.name = QString("Kp_%1").arg(i);
        pt.dataType = "REAL";
        pt.defaultValue = 0.0;
        ptDefs.append(pt);

        ParameterDefinition pd;
        pd.id = id;
        pd.name = pt.name;
        pd.dataType = "REAL";
        pd.defaultValue = pd.currentValue = "0";
        pd.minValue = QStringLiteral("-1000.0");
        pd.maxValue = QStringLiteral("1000.0");
        pd.onlineEditable = true;
        paramDefs.append(pd);
    }
    backend.loadPointDefinitions(ptDefs);
    backend.connectBackend();

    ParameterController controller;
    controller.loadDefinitions(paramDefs);

    const int batches = 100;
    int traditionalAckConfirmed = 0; // Naive system that trusts write ACK alone
    int lhReadbackConfirmed = 0;     // LH ParameterController after readback
    int lhReadbackRejected = 0;      // LH ParameterController detected mismatch
    int injectedFaultBatches = 0;

    for (int b = 1; b <= batches; ++b) {
        const int dropsBefore = backend.injectedSilentDropCount;
        for (int i = 0; i < paramCount; ++i) {
            controller.editParameterByPointId(QString("servo.p%1").arg(i), QString::number(b * 1.5 + i));
        }

        bool finished = false;
        bool readbackOk = false;
        QEventLoop loop;
        const auto conn = QObject::connect(&controller, &ParameterController::readbackFinished, &loop,
            [&](bool ok, const QString&) {
                finished = true;
                readbackOk = ok;
                loop.quit();
            });
        QTimer::singleShot(3000, &loop, &QEventLoop::quit);

        const bool submitted = controller.applyModifiedParametersWithReadbackAsync(&backend, 0, 0);
        if (submitted && !finished) {
            loop.exec();
        }
        QObject::disconnect(conn);

        const bool hadSilentDrop = (backend.injectedSilentDropCount > dropsBefore);
        if (hadSilentDrop) {
            ++injectedFaultBatches;
        }
        // Transport returned ACK=true in every batch
        ++traditionalAckConfirmed;

        if (readbackOk) {
            ++lhReadbackConfirmed;
        } else {
            ++lhReadbackRejected;
        }
    }
    backend.disconnectBackend();

    const int falsePositivesTraditional = injectedFaultBatches;
    const int falsePositivesLH = std::max(0, lhReadbackConfirmed - (batches - injectedFaultBatches));

    return QJsonObject{
        {"batches", batches},
        {"paramsPerBatch", paramCount},
        {"pointSilentDropRate", 0.20},
        {"injectedFaultBatches", injectedFaultBatches},
        {"traditionalWriteAckConfirmed", traditionalAckConfirmed},
        {"traditionalFalsePositives", falsePositivesTraditional},
        {"traditionalFalsePositiveRatePct", (100.0 * falsePositivesTraditional) / batches},
        {"lhReadbackConfirmed", lhReadbackConfirmed},
        {"lhReadbackRejected", lhReadbackRejected},
        {"lhFalsePositives", falsePositivesLH},
        {"lhDetectionRatePct", injectedFaultBatches > 0 ? (100.0 * lhReadbackRejected) / injectedFaultBatches : 100.0},
    };
}

QList<QVariantMap> makeSyntheticRecords(int count, const QDateTime& baseTime)
{
    QList<QVariantMap> recs;
    recs.reserve(count);
    for (int i = 0; i < count; ++i) {
        QVariantMap row;
        row[QStringLiteral("timestamp")] = baseTime.addMSecs(i);
        row[QStringLiteral("varName")] = QString("servo.ch%1").arg(i % 10);
        row[QStringLiteral("value")] = std::sin(i * 0.01) * 10.0;
        row[QStringLiteral("unit")] = QStringLiteral("mm");
        row[QStringLiteral("quality")] = QStringLiteral("Good");
        row[QStringLiteral("valueValid")] = true;
        row[QStringLiteral("origin")] = QStringLiteral("sil");
        recs.append(row);
    }
    return recs;
}

// Exp 3: SQLite High-Frequency Persistence Ablation (Sync Rollback Per-Record vs Sync Rollback Batch vs LH Async WAL)
QJsonObject runExp3SqlitePersistenceAblation()
{
    QTemporaryDir tmpDir;
    const QDateTime baseTime = QDateTime::currentDateTimeUtc();

    auto initSchema = [](const QString& dbPath) -> bool {
        auto& dm = DataManager::instance();
        const bool ok = dm.initialize(dbPath);
        dm.shutdown();
        return ok;
    };

    auto countRows = [](const QString& dbPath, const QString& connName) -> qint64 {
        qint64 rows = -1;
        {
            auto db = QSqlDatabase::addDatabase(QStringLiteral("QSQLITE"), connName);
            db.setDatabaseName(dbPath);
            if (db.open()) {
                QSqlQuery q(db);
                if (q.exec(QStringLiteral("SELECT COUNT(*) FROM runtime_data")) && q.next()) {
                    rows = q.value(0).toLongLong();
                }
            }
            db.close();
        }
        QSqlDatabase::removeDatabase(connName);
        return rows;
    };

    const QString insertSql = QStringLiteral(
        "INSERT INTO runtime_data (timestamp, variable_name, value, unit, quality, value_valid, origin, project_id, configured_device_id, session_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)");

    // Mode A: Synchronous SQLite Default Rollback Journal (DELETE), per-record commit (N=200)
    QJsonObject modeA;
    {
        const int nA = 200;
        const QString dbA = tmpDir.filePath(QStringLiteral("mode_a_sync_per_record.db"));
        initSchema(dbA);
        const auto recs = makeSyntheticRecords(nA, baseTime);

        const QString conn = QStringLiteral("exp3_mode_a");
        std::vector<double> commitLatenciesMs;
        commitLatenciesMs.reserve(nA);
        QElapsedTimer total;
        int execErrors = 0;
        {
            auto db = QSqlDatabase::addDatabase(QStringLiteral("QSQLITE"), conn);
            db.setDatabaseName(dbA);
            db.open();
            QSqlQuery q(db);
            q.exec(QStringLiteral("PRAGMA journal_mode=DELETE;"));
            q.exec(QStringLiteral("PRAGMA synchronous=FULL;"));
            q.prepare(insertSql);

            total.start();
            for (int i = 0; i < nA; ++i) {
                QElapsedTimer op;
                op.start();
                q.bindValue(0, recs[i].value(QStringLiteral("timestamp")).toDateTime().toUTC().toString(Qt::ISODateWithMs));
                q.bindValue(1, recs[i].value(QStringLiteral("varName")));
                q.bindValue(2, recs[i].value(QStringLiteral("value")));
                q.bindValue(3, recs[i].value(QStringLiteral("unit")));
                q.bindValue(4, recs[i].value(QStringLiteral("quality")));
                q.bindValue(5, 1);
                q.bindValue(6, recs[i].value(QStringLiteral("origin")));
                q.bindValue(7, QStringLiteral("bench_proj"));
                q.bindValue(8, QStringLiteral("bench_dev"));
                q.bindValue(9, QStringLiteral("bench_sess"));
                if (!q.exec()) ++execErrors;
                commitLatenciesMs.push_back(static_cast<double>(op.nsecsElapsed()) / 1e6);
            }
            db.close();
        }
        QSqlDatabase::removeDatabase(conn);
        const double totalMs = static_cast<double>(total.nsecsElapsed()) / 1e6;
        const qint64 dbRows = countRows(dbA, QStringLiteral("exp3_mode_a_verify"));
        modeA = QJsonObject{
            {"mode", "Sync_Rollback_PerRecord"},
            {"records", nA},
            {"databaseRows", static_cast<double>(dbRows)},
            {"execErrors", execErrors},
            {"conserved", execErrors == 0 && dbRows == nA},
            {"totalMs", std::round(totalMs * 100.0) / 100.0},
            {"throughputRecPerSec", std::round((nA / (totalMs / 1000.0)) * 10.0) / 10.0},
            {"callerBlockingSamples", static_cast<int>(commitLatenciesMs.size())},
            {"callerBlockingMeanMs", std::round(meanOf(commitLatenciesMs) * 100.0) / 100.0},
            {"callerBlockingSdMs", std::round(sdOf(commitLatenciesMs) * 100.0) / 100.0},
            {"callerBlockingP5Ms", std::round(percentile(commitLatenciesMs, 0.05) * 100.0) / 100.0},
            {"callerBlockingP50Ms", std::round(percentile(commitLatenciesMs, 0.50) * 100.0) / 100.0},
            {"callerBlockingP95Ms", std::round(percentile(commitLatenciesMs, 0.95) * 100.0) / 100.0},
            {"callerBlockingMaxMs", std::round(percentile(commitLatenciesMs, 1.00) * 100.0) / 100.0},
        };
    }

    // Mode B: Synchronous SQLite Rollback Journal (DELETE), 1000-record batch transactions on caller thread (N=5000)
    QJsonObject modeB;
    {
        const int nB = 5000;
        const int batchSize = 1000;
        const QString dbB = tmpDir.filePath(QStringLiteral("mode_b_sync_batch.db"));
        initSchema(dbB);
        const auto recs = makeSyntheticRecords(nB, baseTime);

        const QString conn = QStringLiteral("exp3_mode_b");
        std::vector<double> batchLatenciesMs;
        QElapsedTimer total;
        int execErrors = 0;
        {
            auto db = QSqlDatabase::addDatabase(QStringLiteral("QSQLITE"), conn);
            db.setDatabaseName(dbB);
            db.open();
            QSqlQuery q(db);
            q.exec(QStringLiteral("PRAGMA journal_mode=DELETE;"));
            q.exec(QStringLiteral("PRAGMA synchronous=FULL;"));

            total.start();
            for (int start = 0; start < nB; start += batchSize) {
                QElapsedTimer op;
                op.start();
                db.transaction();
                QSqlQuery ins(db);
                ins.prepare(insertSql);
                const int end = std::min(nB, start + batchSize);
                for (int i = start; i < end; ++i) {
                    ins.bindValue(0, recs[i].value(QStringLiteral("timestamp")).toDateTime().toUTC().toString(Qt::ISODateWithMs));
                    ins.bindValue(1, recs[i].value(QStringLiteral("varName")));
                    ins.bindValue(2, recs[i].value(QStringLiteral("value")));
                    ins.bindValue(3, recs[i].value(QStringLiteral("unit")));
                    ins.bindValue(4, recs[i].value(QStringLiteral("quality")));
                    ins.bindValue(5, 1);
                    ins.bindValue(6, recs[i].value(QStringLiteral("origin")));
                    ins.bindValue(7, QStringLiteral("bench_proj"));
                    ins.bindValue(8, QStringLiteral("bench_dev"));
                    ins.bindValue(9, QStringLiteral("bench_sess"));
                    if (!ins.exec()) ++execErrors;
                }
                if (!db.commit()) ++execErrors;
                batchLatenciesMs.push_back(static_cast<double>(op.nsecsElapsed()) / 1e6);
            }
            db.close();
        }
        QSqlDatabase::removeDatabase(conn);
        const double totalMs = static_cast<double>(total.nsecsElapsed()) / 1e6;
        const qint64 dbRows = countRows(dbB, QStringLiteral("exp3_mode_b_verify"));
        modeB = QJsonObject{
            {"mode", "Sync_Rollback_Batch1000"},
            {"records", nB},
            {"databaseRows", static_cast<double>(dbRows)},
            {"execErrors", execErrors},
            {"conserved", execErrors == 0 && dbRows == nB},
            {"totalMs", std::round(totalMs * 100.0) / 100.0},
            {"throughputRecPerSec", std::round((nB / (totalMs / 1000.0)) * 10.0) / 10.0},
            {"callerBlockingSamples", static_cast<int>(batchLatenciesMs.size())},
            {"callerBlockingMeanMs", std::round(meanOf(batchLatenciesMs) * 100.0) / 100.0},
            {"callerBlockingSdMs", std::round(sdOf(batchLatenciesMs) * 100.0) / 100.0},
            {"callerBlockingP5Ms", std::round(percentile(batchLatenciesMs, 0.05) * 100.0) / 100.0},
            {"callerBlockingP50Ms", std::round(percentile(batchLatenciesMs, 0.50) * 100.0) / 100.0},
            {"callerBlockingP95Ms", std::round(percentile(batchLatenciesMs, 0.95) * 100.0) / 100.0},
            {"callerBlockingMaxMs", std::round(percentile(batchLatenciesMs, 1.00) * 100.0) / 100.0},
        };
    }

    // Mode C: LH Production Core::AsyncDatabaseWorker (WAL mode + dedicated thread + 1000-record chunked transactions, N=20000)
    QJsonObject modeC;
    {
        const int nC = 20000;
        const int batchSize = 500;
        const QString dbC = tmpDir.filePath(QStringLiteral("mode_c_lh_async_wal.db"));
        initSchema(dbC);
        const auto recs = makeSyntheticRecords(nC, baseTime);

        Core::AsyncDatabaseWorker worker;
        worker.startWorker(dbC);

        quint64 committed = 0;
        QObject::connect(&worker, &Core::AsyncDatabaseWorker::batchCommitted,
                         [&](quint64, int count) { committed += count; });

        std::vector<double> enqueueLatenciesMs;
        enqueueLatenciesMs.reserve(nC / batchSize);

        QElapsedTimer total;
        total.start();
        for (int start = 0; start < nC; start += batchSize) {
            const auto slice = recs.mid(start, std::min(batchSize, nC - start));
            QElapsedTimer op;
            op.start();
            worker.enqueueBatch(slice);
            enqueueLatenciesMs.push_back(static_cast<double>(op.nsecsElapsed()) / 1e6);
        }

        // Drain worker queue via event loop
        QEventLoop loop;
        QTimer poll, deadline;
        poll.setInterval(2);
        deadline.setSingleShot(true);
        QObject::connect(&poll, &QTimer::timeout, &loop, [&]() {
            if (committed + worker.droppedRecordCount() >= static_cast<quint64>(nC)
                    && worker.pendingRecordCount() == 0) {
                loop.quit();
            }
        });
        QObject::connect(&deadline, &QTimer::timeout, &loop, &QEventLoop::quit);
        poll.start();
        deadline.start(15000);
        if (committed < static_cast<quint64>(nC)) {
            loop.exec();
        }
        poll.stop();
        deadline.stop();
        const double totalMs = static_cast<double>(total.nsecsElapsed()) / 1e6;
        const quint64 dropped = worker.droppedRecordCount();
        worker.stopWorker(3000);

        qint64 dbRows = -1;
        const QString conn = QStringLiteral("exp3_mode_c_verify");
        {
            auto db = QSqlDatabase::addDatabase(QStringLiteral("QSQLITE"), conn);
            db.setDatabaseName(dbC);
            db.open();
            QSqlQuery q(db);
            if (q.exec(QStringLiteral("SELECT COUNT(*) FROM runtime_data")) && q.next()) {
                dbRows = q.value(0).toLongLong();
            }
            db.close();
        }
        QSqlDatabase::removeDatabase(conn);

        modeC = QJsonObject{
            {"mode", "LH_AsyncDatabaseWorker_WAL"},
            {"records", nC},
            {"committed", static_cast<double>(committed)},
            {"dropped", static_cast<double>(dropped)},
            {"databaseRows", static_cast<double>(dbRows)},
            {"conserved", committed == static_cast<quint64>(nC) && dropped == 0 && dbRows == nC},
            {"totalMs", std::round(totalMs * 100.0) / 100.0},
            {"throughputRecPerSec", std::round((nC / (totalMs / 1000.0)) * 10.0) / 10.0},
            {"callerBlockingSamples", static_cast<int>(enqueueLatenciesMs.size())},
            {"callerBlockingMeanMs", std::round(meanOf(enqueueLatenciesMs) * 1000.0) / 1000.0},
            {"callerBlockingSdMs", std::round(sdOf(enqueueLatenciesMs) * 1000.0) / 1000.0},
            {"callerBlockingP5Ms", std::round(percentile(enqueueLatenciesMs, 0.05) * 1000.0) / 1000.0},
            {"callerBlockingP50Ms", std::round(percentile(enqueueLatenciesMs, 0.50) * 1000.0) / 1000.0},
            {"callerBlockingP95Ms", std::round(percentile(enqueueLatenciesMs, 0.95) * 1000.0) / 1000.0},
            {"callerBlockingMaxMs", std::round(percentile(enqueueLatenciesMs, 1.00) * 1000.0) / 1000.0},
        };
    }

    return QJsonObject{
        {"modeA", modeA},
        {"modeB", modeB},
        {"modeC", modeC},
    };
}

} // namespace

int main(int argc, char** argv)
{
    QCoreApplication app(argc, argv);
    if (argc < 2) {
        return 2;
    }
    const QString outPath = QString::fromLocal8Bit(argv[1]);

    QJsonObject payload;
    payload[QStringLiteral("generatedUtc")] = QDateTime::currentDateTimeUtc().toString(Qt::ISODateWithMs);
    payload[QStringLiteral("exp2a_downloadPollAblation")] = runExp2aDownloadAblation();
    payload[QStringLiteral("exp2b_writeAckVsReadback")] = runExp2bWriteAckVsReadback();
    payload[QStringLiteral("exp3_sqlitePersistenceAblation")] = runExp3SqlitePersistenceAblation();

    QFile file(outPath);
    if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
        return 3;
    }
    file.write(QJsonDocument(payload).toJson(QJsonDocument::Indented));
    file.close();
    return 0;
}
