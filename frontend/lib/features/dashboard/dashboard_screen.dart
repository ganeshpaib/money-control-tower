import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:intl/intl.dart';
import 'package:money_control_tower/core/widgets/loading_view.dart';
import 'package:money_control_tower/core/widgets/error_view.dart';
import 'dashboard_provider.dart';

final _fmt =
    NumberFormat.currency(locale: 'en_IN', symbol: '₹', decimalDigits: 0);

class DashboardScreen extends ConsumerWidget {
  const DashboardScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final dashAsync = ref.watch(dashboardProvider);
    final month = ref.watch(selectedMonthProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard'),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16),
            child: _MonthPicker(month: month),
          ),
        ],
      ),
      body: dashAsync.when(
        data: (data) => _DashboardContent(data: data),
        loading: () => const LoadingView(),
        error: (e, _) => ErrorView(
          message: e.toString(),
          onRetry: () => ref.invalidate(dashboardProvider),
        ),
      ),
    );
  }
}

class _MonthPicker extends ConsumerWidget {
  final String month;
  const _MonthPicker({required this.month});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return DropdownButton<String>(
      value: month,
      underline: const SizedBox(),
      items: _last12Months()
          .map((m) => DropdownMenuItem(value: m, child: Text(m)))
          .toList(),
      onChanged: (v) {
        if (v != null) {
          ref.read(selectedMonthProvider.notifier).state = v;
        }
      },
    );
  }

  List<String> _last12Months() {
    final now = DateTime.now();
    return List.generate(12, (i) {
      final d = DateTime(now.year, now.month - i, 1);
      return '${d.year}-${d.month.toString().padLeft(2, '0')}';
    });
  }
}

class _DashboardContent extends StatelessWidget {
  final Map<String, dynamic> data;
  const _DashboardContent({required this.data});

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _KpiRow(data: data),
          const SizedBox(height: 24),
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(child: _DonutChart(data: data)),
              const SizedBox(width: 16),
              Expanded(child: _TopPayeesChart(data: data)),
            ],
          ),
          const SizedBox(height: 16),
          _BalanceTrendChart(data: data),
        ],
      ),
    );
  }
}

class _KpiRow extends StatelessWidget {
  final Map<String, dynamic> data;
  const _KpiRow({required this.data});

  @override
  Widget build(BuildContext context) {
    final kpis = [
      ('Income', data['total_income'], const Color(0xFF22C55E)),
      ('Expenses', data['total_expenses'], const Color(0xFFEF4444)),
      ('Investments', data['total_investments'], const Color(0xFFF59E0B)),
      ('Net Savings', data['net_savings'], const Color(0xFF6366F1)),
      ('Savings Rate', null, const Color(0xFF0EA5E9)),
      ('Closing Balance', data['closing_balance'], const Color(0xFF64748B)),
    ];

    return Wrap(
      spacing: 12,
      runSpacing: 12,
      children: kpis.map((kpi) {
        final (label, value, color) = kpi;
        return SizedBox(
          width: 200,
          child: Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(width: 4, height: 40, color: color),
                  const SizedBox(height: 8),
                  Text(label,
                      style: const TextStyle(
                          color: Colors.grey, fontSize: 12)),
                  const SizedBox(height: 4),
                  Text(
                    label == 'Savings Rate'
                        ? '${(data['savings_rate'] as num).toStringAsFixed(1)}%'
                        : _fmt.format(value ?? 0),
                    style: const TextStyle(
                        fontSize: 20, fontWeight: FontWeight.bold),
                  ),
                ],
              ),
            ),
          ),
        );
      }).toList(),
    );
  }
}

class _DonutChart extends StatelessWidget {
  final Map<String, dynamic> data;
  const _DonutChart({required this.data});

  static const _colors = [
    Color(0xFFF97316),
    Color(0xFF6366F1),
    Color(0xFF22C55E),
    Color(0xFFEF4444),
    Color(0xFF0EA5E9),
    Color(0xFFF59E0B),
  ];

  @override
  Widget build(BuildContext context) {
    final categories =
        (data['by_category'] as List?)?.cast<Map<String, dynamic>>() ?? [];
    if (categories.isEmpty) {
      return const Card(
          child: Padding(
        padding: EdgeInsets.all(24),
        child: Center(child: Text('No expense data')),
      ));
    }

    final total =
        categories.fold<double>(0, (s, c) => s + (c['amount'] as num));

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Expenses by Category',
                style: TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 16),
            SizedBox(
              height: 200,
              child: PieChart(
                PieChartData(
                  sections: categories.asMap().entries.map((e) {
                    final cat = e.value;
                    final pct =
                        (cat['amount'] as num) / total * 100;
                    return PieChartSectionData(
                      value: (cat['amount'] as num).toDouble(),
                      color: _colors[e.key % _colors.length],
                      title: '${pct.toStringAsFixed(0)}%',
                      radius: 80,
                      titleStyle: const TextStyle(
                          color: Colors.white, fontSize: 11),
                    );
                  }).toList(),
                  centerSpaceRadius: 40,
                ),
              ),
            ),
            const SizedBox(height: 8),
            ...categories.asMap().entries.map((e) {
              final cat = e.value;
              return Padding(
                padding: const EdgeInsets.symmetric(vertical: 2),
                child: Row(children: [
                  Container(
                      width: 10,
                      height: 10,
                      color: _colors[e.key % _colors.length]),
                  const SizedBox(width: 6),
                  Expanded(
                      child: Text(cat['category'] as String,
                          style: const TextStyle(fontSize: 12))),
                  Text(_fmt.format(cat['amount']),
                      style: const TextStyle(
                          fontSize: 12, fontWeight: FontWeight.w500)),
                ]),
              );
            }),
          ],
        ),
      ),
    );
  }
}

class _TopPayeesChart extends StatelessWidget {
  final Map<String, dynamic> data;
  const _TopPayeesChart({required this.data});

  @override
  Widget build(BuildContext context) {
    final payees =
        (data['top_payees'] as List?)?.cast<Map<String, dynamic>>() ?? [];
    if (payees.isEmpty) {
      return const Card(
          child: Padding(
        padding: EdgeInsets.all(24),
        child: Center(child: Text('No payee data')),
      ));
    }

    final maxAmt = (payees.first['amount'] as num).toDouble();

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Top Payees',
                style: TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 16),
            SizedBox(
              height: 240,
              child: BarChart(
                BarChartData(
                  barGroups: payees.asMap().entries.map((e) {
                    return BarChartGroupData(
                      x: e.key,
                      barRods: [
                        BarChartRodData(
                          toY: (e.value['amount'] as num).toDouble(),
                          color: const Color(0xFF6366F1),
                          width: 16,
                          borderRadius: BorderRadius.circular(4),
                        ),
                      ],
                    );
                  }).toList(),
                  titlesData: FlTitlesData(
                    leftTitles: const AxisTitles(
                        sideTitles: SideTitles(showTitles: false)),
                    topTitles: const AxisTitles(
                        sideTitles: SideTitles(showTitles: false)),
                    rightTitles: const AxisTitles(
                        sideTitles: SideTitles(showTitles: false)),
                    bottomTitles: AxisTitles(
                      sideTitles: SideTitles(
                        showTitles: true,
                        getTitlesWidget: (v, _) {
                          final i = v.toInt();
                          if (i >= payees.length) return const SizedBox();
                          final label =
                              payees[i]['description'] as String;
                          return Padding(
                            padding: const EdgeInsets.only(top: 4),
                            child: Text(
                              label.length > 8
                                  ? '${label.substring(0, 8)}…'
                                  : label,
                              style: const TextStyle(fontSize: 9),
                            ),
                          );
                        },
                        reservedSize: 28,
                      ),
                    ),
                  ),
                  maxY: maxAmt * 1.1,
                  gridData: const FlGridData(show: false),
                  borderData: FlBorderData(show: false),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _BalanceTrendChart extends StatelessWidget {
  final Map<String, dynamic> data;
  const _BalanceTrendChart({required this.data});

  @override
  Widget build(BuildContext context) {
    final trend =
        (data['balance_trend'] as List?)?.cast<Map<String, dynamic>>() ??
            [];
    if (trend.isEmpty) return const SizedBox();

    final spots = trend.asMap().entries.map((e) {
      return FlSpot(
          e.key.toDouble(), (e.value['balance'] as num).toDouble());
    }).toList();

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Balance Trend',
                style: TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 16),
            SizedBox(
              height: 180,
              child: LineChart(
                LineChartData(
                  lineBarsData: [
                    LineChartBarData(
                      spots: spots,
                      isCurved: true,
                      color: const Color(0xFF6366F1),
                      barWidth: 2,
                      dotData: const FlDotData(show: false),
                      belowBarData: BarAreaData(
                        show: true,
                        color: const Color(0xFF6366F1).withValues(alpha: 0.1),
                      ),
                    ),
                  ],
                  titlesData: const FlTitlesData(
                    topTitles: AxisTitles(
                        sideTitles: SideTitles(showTitles: false)),
                    bottomTitles: AxisTitles(
                        sideTitles: SideTitles(showTitles: false)),
                    rightTitles: AxisTitles(
                        sideTitles: SideTitles(showTitles: false)),
                  ),
                  gridData: const FlGridData(show: false),
                  borderData: FlBorderData(show: false),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
