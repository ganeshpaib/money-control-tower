import 'package:money_control_tower/core/network/api_client.dart';

class CategoriesRepository {
  Future<List<Map<String, dynamic>>> listCategories() async {
    final response = await apiClient.get('/categories');
    return (response.data as List).cast<Map<String, dynamic>>();
  }

  Future<Map<String, dynamic>> createCategory(
      String name, String color) async {
    final response = await apiClient
        .post('/categories', data: {'name': name, 'color': color});
    return response.data as Map<String, dynamic>;
  }

  Future<void> deleteCategory(String id) async {
    await apiClient.delete('/categories/$id');
  }
}
