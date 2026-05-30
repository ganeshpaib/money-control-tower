import 'package:money_control_tower/core/network/api_client.dart';

class DashboardRepository {
  Future<Map<String, dynamic>> getMonthlyDashboard(String month) async {
    final response =
        await apiClient.get('/dashboard/monthly', params: {'month': month});
    return response.data as Map<String, dynamic>;
  }
}
