import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'dashboard_repository.dart';

final dashboardRepositoryProvider =
    Provider((_) => DashboardRepository());

final selectedMonthProvider = StateProvider<String>((ref) {
  final now = DateTime.now();
  return '${now.year}-${now.month.toString().padLeft(2, '0')}';
});

final dashboardProvider =
    FutureProvider<Map<String, dynamic>>((ref) {
  final month = ref.watch(selectedMonthProvider);
  return ref
      .read(dashboardRepositoryProvider)
      .getMonthlyDashboard(month);
});
