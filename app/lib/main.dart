import 'dart:convert';
import 'dart:typed_data';
import 'package:material_ui/material_ui.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';
import 'package:printing/printing.dart';

void main() {
  runApp(const OnionCheckApp());
}

class OnionCheckApp extends StatelessWidget {
  const OnionCheckApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'OnionCheck',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF8B2635)),
        useMaterial3: true,
      ),
      home: const GradingHomePage(),
    );
  }
}

class GradeRunResult {
  final bool isMock;
  final String lotNo;
  final Map<String, dynamic> result;
  final Uint8List annotatedImageBytes;
  final Uint8List pdfBytes;

  GradeRunResult({
    required this.isMock,
    required this.lotNo,
    required this.result,
    required this.annotatedImageBytes,
    required this.pdfBytes,
  });
}

class GradingHomePage extends StatefulWidget {
  const GradingHomePage({super.key});

  @override
  State<GradingHomePage> createState() => _GradingHomePageState();
}

class _GradingHomePageState extends State<GradingHomePage> {
  final _backendController = TextEditingController(text: 'http://127.0.0.1:7860');
  final _lotController = TextEditingController(text: 'LOT-001');
  final _coinController = TextEditingController();
  final _picker = ImagePicker();

  bool _loading = false;
  String? _errorMessage;
  GradeRunResult? _primary;
  GradeRunResult? _turned;

  @override
  void dispose() {
    _backendController.dispose();
    _lotController.dispose();
    _coinController.dispose();
    super.dispose();
  }

  Future<void> _pickAndGrade(ImageSource source, {required bool isTurnedPhoto}) async {
    try {
      final XFile? picked = await _picker.pickImage(source: source, imageQuality: 90);
      if (picked == null) return;

      setState(() {
        _loading = true;
        _errorMessage = null;
      });

      final bytes = await picked.readAsBytes();
      final baseUrl = _backendController.text.trim().replaceAll(RegExp(r'/+$'), '');
      final uri = Uri.parse('$baseUrl/grade');

      final request = http.MultipartRequest('POST', uri)
        ..fields['lot_no'] = _lotController.text.trim().isEmpty ? 'LOT-001' : _lotController.text.trim()
        ..files.add(http.MultipartFile.fromBytes('file', bytes, filename: picked.name));

      final coinText = _coinController.text.trim();
      if (coinText.isNotEmpty) {
        final parsedCoin = double.tryParse(coinText);
        if (parsedCoin == null || parsedCoin <= 0) {
          throw Exception('Coin diameter must be a positive number in mm (e.g. 27).');
        }
        request.fields['coin_mm'] = parsedCoin.toString();
      }

      final streamed = await request.send().timeout(const Duration(seconds: 30));
      final response = await http.Response.fromStream(streamed);

      if (response.statusCode != 200) {
        String detail = 'Server error (${response.statusCode})';
        try {
          final body = jsonDecode(response.body) as Map<String, dynamic>;
          detail = body['detail']?.toString() ?? detail;
        } catch (_) {}
        throw Exception(detail);
      }

      final data = jsonDecode(response.body) as Map<String, dynamic>;
      final parsed = GradeRunResult(
        isMock: data['is_mock'] == true,
        lotNo: data['lot_no']?.toString() ?? 'LOT-001',
        result: data['result'] as Map<String, dynamic>,
        annotatedImageBytes: base64Decode(data['annotated_image_b64'] as String),
        pdfBytes: base64Decode(data['pdf_b64'] as String),
      );

      setState(() {
        if (isTurnedPhoto) {
          _turned = parsed;
        } else {
          _primary = parsed;
          _turned = null;
        }
      });
    } catch (e) {
      setState(() {
        _errorMessage = e.toString().replaceFirst('Exception: ', '');
      });
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _downloadPdf(GradeRunResult run) async {
    await Printing.sharePdf(
      bytes: run.pdfBytes,
      filename: 'onioncheck_${run.lotNo}.pdf',
    );
  }

  @override
  Widget build(BuildContext context) {
    final active = _primary;
    final total = active?.result['total'] ?? 0;

    return Scaffold(
      appBar: AppBar(
        title: const Text('OnionCheck'),
        centerTitle: false,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 900),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        TextField(
                          controller: _backendController,
                          decoration: const InputDecoration(
                            labelText: 'Backend API URL (Local or Hugging Face Space)',
                            border: OutlineInputBorder(),
                          ),
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            Expanded(
                              child: TextField(
                                controller: _lotController,
                                decoration: const InputDecoration(
                                  labelText: 'Lot Number',
                                  border: OutlineInputBorder(),
                                ),
                              ),
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: TextField(
                                controller: _coinController,
                                keyboardType: TextInputType.number,
                                decoration: const InputDecoration(
                                  labelText: 'Coin mm (optional, e.g. 27)',
                                  border: OutlineInputBorder(),
                                ),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 14),
                        Wrap(
                          spacing: 10,
                          runSpacing: 10,
                          children: [
                            FilledButton.icon(
                              onPressed: _loading ? null : () => _pickAndGrade(ImageSource.gallery, isTurnedPhoto: false),
                              icon: const Icon(Icons.photo_library),
                              label: const Text('Upload Photo'),
                            ),
                            OutlinedButton.icon(
                              onPressed: _loading ? null : () => _pickAndGrade(ImageSource.camera, isTurnedPhoto: false),
                              icon: const Icon(Icons.camera_alt),
                              label: const Text('Take Photo'),
                            ),
                            if (active != null)
                              OutlinedButton.icon(
                                onPressed: _loading ? null : () => _pickAndGrade(ImageSource.gallery, isTurnedPhoto: true),
                                icon: const Icon(Icons.flip_camera_android),
                                label: const Text('Add Turned-Onions Photo'),
                              ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
                if (_loading) ...[
                  const SizedBox(height: 16),
                  const LinearProgressIndicator(),
                ],
                if (_errorMessage != null) ...[
                  const SizedBox(height: 12),
                  MaterialBanner(
                    backgroundColor: Colors.red.shade50,
                    content: Text(_errorMessage!, style: TextStyle(color: Colors.red.shade900)),
                    actions: [
                      TextButton(
                        onPressed: () => setState(() => _errorMessage = null),
                        child: const Text('Dismiss'),
                      ),
                    ],
                  ),
                ],
                if (active != null) ...[
                  const SizedBox(height: 12),
                  if (active.isMock)
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.amber.shade100,
                        borderRadius: BorderRadius.circular(8),
                        border: Border.all(color: Colors.amber.shade700),
                      ),
                      child: const Text(
                        'DEMO DATA, not a real result (models/best.pt not loaded)',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                    ),
                  if (total == 0) ...[
                    const SizedBox(height: 8),
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.orange.shade50,
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: const Text('No onions detected in this photo. Try spreading them out with better lighting.'),
                    ),
                  ],
                  const SizedBox(height: 12),
                  _buildSummaryRow(active.result),
                  const SizedBox(height: 12),
                  _buildImagesSection(active, _turned),
                  const SizedBox(height: 12),
                  FilledButton.icon(
                    onPressed: () => _downloadPdf(active),
                    icon: const Icon(Icons.picture_as_pdf),
                    label: const Text('Download / Share PDF Report'),
                  ),
                  const SizedBox(height: 16),
                  _buildItemsTable(active.result),
                  const SizedBox(height: 12),
                  Text(
                    'Limits: A top-down photo misses the underside and internal rot. '
                    'Touching onions may be missed. Percentages are by onion count, not weight.',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildSummaryRow(Map<String, dynamic> result) {
    final sizeMeasured = result['size_measured'] == true;
    final ursValue = sizeMeasured ? '${result['urs_pct']}%' : 'not measured';

    return Wrap(
      spacing: 10,
      runSpacing: 10,
      children: [
        _metricCard('Total Onions', '${result['total']}'),
        _metricCard('Grade A', '${result['grade_a_pct']}%'),
        _metricCard('URS', ursValue),
        _metricCard('Rejected', '${result['rejected_pct']}%'),
      ],
    );
  }

  Widget _metricCard(String label, String value) {
    return SizedBox(
      width: 165,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(label, style: const TextStyle(fontSize: 12, color: Colors.black54)),
              const SizedBox(height: 4),
              Text(value, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildImagesSection(GradeRunResult primary, GradeRunResult? turned) {
    if (turned == null) {
      return ClipRRect(
        borderRadius: BorderRadius.circular(8),
        child: Image.memory(primary.annotatedImageBytes, fit: BoxFit.contain),
      );
    }
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Column(
            children: [
              const Text('Side 1 (Original)', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 6),
              Image.memory(primary.annotatedImageBytes, fit: BoxFit.contain),
            ],
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            children: [
              const Text('Side 2 (Turned)', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 6),
              Image.memory(turned.annotatedImageBytes, fit: BoxFit.contain),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildItemsTable(Map<String, dynamic> result) {
    final items = (result['items'] as List<dynamic>? ?? []);
    if (items.isEmpty) return const SizedBox.shrink();

    return Card(
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: DataTable(
          columns: const [
            DataColumn(label: Text('#')),
            DataColumn(label: Text('Label')),
            DataColumn(label: Text('Conf')),
            DataColumn(label: Text('Size (mm)')),
            DataColumn(label: Text('Reason')),
          ],
          rows: List<DataRow>.generate(items.length, (i) {
            final item = items[i] as Map<String, dynamic>;
            return DataRow(
              cells: [
                DataCell(Text('${i + 1}')),
                DataCell(Text('${item['label']}')),
                DataCell(Text((item['confidence'] as num).toStringAsFixed(2))),
                DataCell(Text(item['size_mm'] != null ? '${item['size_mm']}' : '-')),
                DataCell(Text('${item['reason']}')),
              ],
            );
          }),
        ),
      ),
    );
  }
}
